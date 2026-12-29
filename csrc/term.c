#if defined(__APPLE__) && !defined(_DARWIN_C_SOURCE)
#define _DARWIN_C_SOURCE
#endif

#include "sys.h"

#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>

#define SYS_EV_PROC 32
#define SYS_MAX_PROCS 16

struct sys_proc_slot {
    int in_use;
    pid_t pid;
    int fd;
    int reaped;
    int exit_status;
};

static struct sys_proc_slot g_procs[SYS_MAX_PROCS];

static struct termios g_orig_termios;
static int g_have_orig_termios = 0;

static int g_orig_stdin_flags = 0;
static int g_have_orig_stdin_flags = 0;

static int g_sig_pipe[2] = {-1, -1};
static int g_signals_installed = 0;
static volatile sig_atomic_t g_pending_mask = 0;

static void on_signal(int sig) {
    int saved_errno = errno;
    int bit = 0;

    switch (sig) {
        case SIGWINCH:
            bit = SYS_EV_RESIZE;
            break;
        case SIGTERM:
        case SIGHUP:
        case SIGINT:
            bit = SYS_EV_QUIT;
            break;
        case SIGCONT:
            bit = SYS_EV_CONT;
            break;
        default:
            break;
    }

    if (bit != 0) {
        (void)__atomic_fetch_or(&g_pending_mask, bit, __ATOMIC_RELEASE);
        if (g_sig_pipe[1] >= 0) {
            uint8_t byte = (uint8_t)bit;
            ssize_t r = write(g_sig_pipe[1], &byte, 1);
            (void)r;
        }
    }

    errno = saved_errno;
}

static void install_signals(void) {
    if (g_signals_installed) {
        return;
    }

    if (g_sig_pipe[0] < 0) {
#ifdef __APPLE__
        if (pipe(g_sig_pipe) != 0) {
            g_sig_pipe[0] = -1;
            g_sig_pipe[1] = -1;
        } else {
            for (int i = 0; i < 2; i++) {
                int fd_flags = fcntl(g_sig_pipe[i], F_GETFD, 0);
                int fl_flags = fcntl(g_sig_pipe[i], F_GETFL, 0);
                if (fd_flags < 0 || fcntl(g_sig_pipe[i], F_SETFD, fd_flags | FD_CLOEXEC) < 0 ||
                    fl_flags < 0 || fcntl(g_sig_pipe[i], F_SETFL, fl_flags | O_NONBLOCK) < 0) {
                    (void)close(g_sig_pipe[0]);
                    (void)close(g_sig_pipe[1]);
                    g_sig_pipe[0] = -1;
                    g_sig_pipe[1] = -1;
                    break;
                }
            }
        }
#else
        if (pipe2(g_sig_pipe, O_NONBLOCK | O_CLOEXEC) != 0) {
            g_sig_pipe[0] = -1;
            g_sig_pipe[1] = -1;
        }
#endif
    }

    struct sigaction sa;
    sa.sa_handler = on_signal;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = 0;

    (void)sigaction(SIGWINCH, &sa, NULL);
    (void)sigaction(SIGTERM, &sa, NULL);
    (void)sigaction(SIGHUP, &sa, NULL);
    (void)sigaction(SIGINT, &sa, NULL);
    (void)sigaction(SIGCONT, &sa, NULL);

    g_signals_installed = 1;
}

static void drain_sig_pipe(void) {
    if (g_sig_pipe[0] < 0) {
        return;
    }
    uint8_t scratch[64];
    for (;;) {
        ssize_t n = read(g_sig_pipe[0], scratch, sizeof(scratch));
        if (n > 0) {
            continue;
        }
        if (n < 0 && errno == EINTR) {
            continue;
        }
        break;
    }
}

int32_t sys_term_is_tty(void) {
    return (isatty(STDIN_FILENO) && isatty(STDOUT_FILENO)) ? 1 : 0;
}

int32_t sys_term_size(void) {
    struct winsize ws;
    ws.ws_row = 0;
    ws.ws_col = 0;

    if (ioctl(STDOUT_FILENO, TIOCGWINSZ, &ws) != 0 || ws.ws_row == 0 || ws.ws_col == 0) {
        ws.ws_row = 0;
        ws.ws_col = 0;
        if (ioctl(STDIN_FILENO, TIOCGWINSZ, &ws) != 0 || ws.ws_row == 0 || ws.ws_col == 0) {
            return (24 << 16) | 80;
        }
    }

    return ((int32_t)(uint16_t)ws.ws_row << 16) | (int32_t)(uint16_t)ws.ws_col;
}

int32_t sys_term_raw(void) {
    install_signals();

    if (!g_have_orig_termios) {
        if (tcgetattr(STDIN_FILENO, &g_orig_termios) != 0) {
            return -1;
        }
        g_have_orig_termios = 1;
    }

    struct termios raw = g_orig_termios;
    raw.c_iflag &= (tcflag_t)~(IXON | ICRNL);
    raw.c_lflag &= (tcflag_t)~(ECHO | ECHONL | ICANON | ISIG | IEXTEN);
    raw.c_cc[VMIN] = 0;
    raw.c_cc[VTIME] = 0;

    if (tcsetattr(STDIN_FILENO, TCSANOW, &raw) != 0) {
        return -1;
    }

    if (!g_have_orig_stdin_flags) {
        int fl = fcntl(STDIN_FILENO, F_GETFL, 0);
        if (fl >= 0) {
            g_orig_stdin_flags = fl;
            g_have_orig_stdin_flags = 1;
            (void)fcntl(STDIN_FILENO, F_SETFL, fl | O_NONBLOCK);
        }
    } else {
        (void)fcntl(STDIN_FILENO, F_SETFL, g_orig_stdin_flags | O_NONBLOCK);
    }

    return 0;
}

void sys_term_cook(void) {
    if (g_have_orig_termios) {
        (void)tcsetattr(STDIN_FILENO, TCSANOW, &g_orig_termios);
    }
    if (g_have_orig_stdin_flags) {
        (void)fcntl(STDIN_FILENO, F_SETFL, g_orig_stdin_flags);
    }
}

int32_t sys_term_read(uint8_t *buf, size_t len) {
    if (buf == NULL || len == 0) {
        return 0;
    }

    ssize_t n = read(STDIN_FILENO, buf, len);
    if (n > 0) {
        return (int32_t)n;
    }
    if (n == 0) {
        return -1;
    }
    if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
        return 0;
    }
    return -1;
}

int32_t sys_term_write(const uint8_t *buf, size_t len) {
    if (buf == NULL || len == 0) {
        return 0;
    }

    size_t written = 0;
    while (written < len) {
        ssize_t n = write(STDOUT_FILENO, buf + written, len - written);
        if (n > 0) {
            written += (size_t)n;
            continue;
        }
        if (n < 0 && errno == EINTR) {
            continue;
        }
        if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            struct pollfd pfd;
            pfd.fd = STDOUT_FILENO;
            pfd.events = POLLOUT;
            pfd.revents = 0;
            int pr = poll(&pfd, 1, 50);
            if (pr < 0 && errno != EINTR) {
                return -1;
            }
            continue;
        }
        return -1;
    }

    return (int32_t)written;
}

int32_t sys_pending_events(void) {
    return (int32_t)__atomic_exchange_n(&g_pending_mask, 0, __ATOMIC_ACQ_REL);
}

int32_t sys_wait(int32_t timeout_ms) {
    struct pollfd fds[3 + SYS_MAX_PROCS];
    nfds_t nfds = 0;
    int stdin_idx = -1;
    int net_idx = -1;
    int sig_idx = -1;
    int proc_idxs[SYS_MAX_PROCS];
    int proc_count = 0;

    stdin_idx = (int)nfds;
    fds[nfds].fd = STDIN_FILENO;
    fds[nfds].events = POLLIN;
    fds[nfds].revents = 0;
    nfds++;

    int32_t net_fd = sys_net_wake_fd();
    if (net_fd >= 0) {
        net_idx = (int)nfds;
        fds[nfds].fd = net_fd;
        fds[nfds].events = POLLIN;
        fds[nfds].revents = 0;
        nfds++;
    }

    if (g_sig_pipe[0] >= 0) {
        sig_idx = (int)nfds;
        fds[nfds].fd = g_sig_pipe[0];
        fds[nfds].events = POLLIN;
        fds[nfds].revents = 0;
        nfds++;
    }

    for (int i = 0; i < SYS_MAX_PROCS; i++) {
        if (g_procs[i].in_use && g_procs[i].fd >= 0) {
            proc_idxs[proc_count++] = (int)nfds;
            fds[nfds].fd = g_procs[i].fd;
            fds[nfds].events = POLLIN;
            fds[nfds].revents = 0;
            nfds++;
        }
    }

    int ready = poll(fds, nfds, timeout_ms);
    int32_t ev = 0;

    if (ready > 0) {
        if (stdin_idx >= 0 && (fds[stdin_idx].revents & (POLLIN | POLLHUP | POLLERR))) {
            ev |= SYS_EV_STDIN;
        }
        if (net_idx >= 0 && (fds[net_idx].revents & (POLLIN | POLLHUP | POLLERR))) {
            ev |= SYS_EV_NET;
        }
        if (sig_idx >= 0 && (fds[sig_idx].revents & POLLIN)) {
            drain_sig_pipe();
        }
        for (int i = 0; i < proc_count; i++) {
            int idx = proc_idxs[i];
            if (fds[idx].revents & (POLLIN | POLLHUP | POLLERR)) {
                ev |= SYS_EV_PROC;
                break;
            }
        }
    }

    ev |= sys_pending_events();
    return ev;
}

static char *dup_bytes_cstr(const uint8_t *buf, size_t len) {
    char *s = (char *)malloc(len + 1);
    if (s == NULL) {
        return NULL;
    }
    if (len > 0) {
        memcpy(s, buf, len);
    }
    s[len] = '\0';
    return s;
}

static int32_t decode_wait_status(int wstatus) {
    if (WIFEXITED(wstatus)) {
        return (int32_t)WEXITSTATUS(wstatus);
    }
    if (WIFSIGNALED(wstatus)) {
        return 128 + (int32_t)WTERMSIG(wstatus);
    }
    return 1;
}

int32_t sys_proc_start(
    const uint8_t *cmd, size_t cmd_len,
    const uint8_t *cwd, size_t cwd_len
) {
    if (cmd == NULL || cmd_len == 0) {
        return -1;
    }

    int slot_idx = -1;
    for (int i = 0; i < SYS_MAX_PROCS; i++) {
        if (!g_procs[i].in_use) {
            slot_idx = i;
            break;
        }
    }
    if (slot_idx < 0) {
        return -1;
    }

    char *cmd_cstr = dup_bytes_cstr(cmd, cmd_len);
    if (cmd_cstr == NULL) {
        return -1;
    }

    char *cwd_cstr = NULL;
    if (cwd != NULL && cwd_len > 0) {
        cwd_cstr = dup_bytes_cstr(cwd, cwd_len);
        if (cwd_cstr == NULL) {
            free(cmd_cstr);
            return -1;
        }
    }

    int pfd[2] = {-1, -1};
#ifdef __APPLE__
    if (pipe(pfd) != 0) {
        free(cmd_cstr);
        free(cwd_cstr);
        return -1;
    }
    for (int i = 0; i < 2; i++) {
        int fd_flags = fcntl(pfd[i], F_GETFD, 0);
        if (fd_flags < 0 || fcntl(pfd[i], F_SETFD, fd_flags | FD_CLOEXEC) < 0) {
            (void)close(pfd[0]);
            (void)close(pfd[1]);
            free(cmd_cstr);
            free(cwd_cstr);
            return -1;
        }
    }
#else
    if (pipe2(pfd, O_CLOEXEC) != 0) {
        free(cmd_cstr);
        free(cwd_cstr);
        return -1;
    }
#endif

    pid_t pid = fork();
    if (pid < 0) {
        (void)close(pfd[0]);
        (void)close(pfd[1]);
        free(cmd_cstr);
        free(cwd_cstr);
        return -1;
    }

    if (pid == 0) {
        (void)setpgid(0, 0);

        struct sigaction sa;
        sa.sa_handler = SIG_DFL;
        sigemptyset(&sa.sa_mask);
        sa.sa_flags = 0;
        (void)sigaction(SIGWINCH, &sa, NULL);
        (void)sigaction(SIGTERM, &sa, NULL);
        (void)sigaction(SIGHUP, &sa, NULL);
        (void)sigaction(SIGINT, &sa, NULL);
        (void)sigaction(SIGCONT, &sa, NULL);

        int devnull = open("/dev/null", O_RDONLY);
        if (devnull >= 0) {
            (void)dup2(devnull, STDIN_FILENO);
            if (devnull != STDIN_FILENO) {
                (void)close(devnull);
            }
        }

        (void)dup2(pfd[1], STDOUT_FILENO);
        (void)dup2(pfd[1], STDERR_FILENO);
        (void)close(pfd[0]);
        (void)close(pfd[1]);

        if (cwd_cstr != NULL && chdir(cwd_cstr) != 0) {
            _exit(126);
        }

        execl("/bin/sh", "sh", "-c", cmd_cstr, (char *)NULL);
        _exit(127);
    }

    /* Parent */
    (void)setpgid(pid, pid);
    (void)close(pfd[1]);
    free(cmd_cstr);
    free(cwd_cstr);

    int fl = fcntl(pfd[0], F_GETFL, 0);
    if (fl >= 0) {
        (void)fcntl(pfd[0], F_SETFL, fl | O_NONBLOCK);
    }

    g_procs[slot_idx].in_use = 1;
    g_procs[slot_idx].pid = pid;
    g_procs[slot_idx].fd = pfd[0];
    g_procs[slot_idx].reaped = 0;
    g_procs[slot_idx].exit_status = -1;
    return (int32_t)slot_idx;
}

int32_t sys_proc_read(int32_t handle, uint8_t *buf, size_t cap) {
    if (handle < 0 || handle >= SYS_MAX_PROCS || !g_procs[handle].in_use) {
        return -2;
    }
    struct sys_proc_slot *slot = &g_procs[handle];
    if (slot->fd < 0) {
        return -1;
    }
    if (buf == NULL || cap == 0) {
        return 0;
    }

    ssize_t n = read(slot->fd, buf, cap);
    if (n > 0) {
        return (int32_t)n;
    }
    if (n == 0) {
        (void)close(slot->fd);
        slot->fd = -1;
        return -1;
    }
    if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
        return 0;
    }
    (void)close(slot->fd);
    slot->fd = -1;
    return -2;
}

int32_t sys_proc_status(int32_t handle) {
    if (handle < 0 || handle >= SYS_MAX_PROCS || !g_procs[handle].in_use) {
        return -1;
    }
    struct sys_proc_slot *slot = &g_procs[handle];
    if (slot->reaped) {
        return slot->exit_status;
    }

    int wstatus = 0;
    pid_t r = waitpid(slot->pid, &wstatus, WNOHANG);
    if (r == 0) {
        return -1;
    }
    if (r == slot->pid) {
        slot->reaped = 1;
        slot->exit_status = decode_wait_status(wstatus);
        return slot->exit_status;
    }
    if (r < 0 && errno == ECHILD) {
        slot->reaped = 1;
        slot->exit_status = 1;
        return slot->exit_status;
    }
    return -1;
}

void sys_proc_kill(int32_t handle) {
    if (handle < 0 || handle >= SYS_MAX_PROCS || !g_procs[handle].in_use) {
        return;
    }
    struct sys_proc_slot *slot = &g_procs[handle];
    if (slot->fd >= 0) {
        (void)close(slot->fd);
        slot->fd = -1;
    }
    if (!slot->reaped && slot->pid > 0) {
        (void)kill(-slot->pid, SIGKILL);
        int wstatus = 0;
        pid_t r;
        do {
            r = waitpid(slot->pid, &wstatus, 0);
        } while (r < 0 && errno == EINTR);
        slot->reaped = 1;
        slot->exit_status = (r == slot->pid) ? decode_wait_status(wstatus) : (128 + SIGKILL);
    }
    slot->in_use = 0;
    slot->pid = -1;
}

void sys_proc_close(int32_t handle) {
    if (handle < 0 || handle >= SYS_MAX_PROCS || !g_procs[handle].in_use) {
        return;
    }
    struct sys_proc_slot *slot = &g_procs[handle];
    if (slot->fd >= 0) {
        (void)close(slot->fd);
        slot->fd = -1;
    }
    if (!slot->reaped && slot->pid > 0) {
        (void)kill(-slot->pid, SIGKILL);
        int wstatus = 0;
        pid_t r;
        do {
            r = waitpid(slot->pid, &wstatus, 0);
        } while (r < 0 && errno == EINTR);
    }
    slot->in_use = 0;
    slot->pid = -1;
    slot->reaped = 0;
    slot->exit_status = -1;
}

void sys_term_cleanup(void) {
    sys_term_cook();
}
