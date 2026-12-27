#if defined(__APPLE__) && !defined(_DARWIN_C_SOURCE)
#define _DARWIN_C_SOURCE
#endif

#include "sys.h"

#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef __APPLE__
#include <sys/event.h>
#else
#include <sys/epoll.h>
#endif
#include <sys/socket.h>
#include <unistd.h>

/* -------------------------------------------------------------------------- */
/* Minimal libcurl ABI definitions (zero build-time -lcurl dependency)        */
/* -------------------------------------------------------------------------- */

typedef void bb_CURL;
typedef int  bb_CURLcode;
typedef int  bb_curl_socket_t;

struct bb_curl_slist {
    char *data;
    struct bb_curl_slist *next;
};

struct bb_curl_sockaddr {
    int family;
    int socktype;
    int protocol;
    unsigned int addrlen;
    struct sockaddr addr;
};

#define BB_CURLE_OK                     0
#define BB_CURL_GLOBAL_DEFAULT          3L
#define BB_CURL_SOCKET_BAD              (-1)
#define BB_CURL_ERROR_SIZE              256

#define BB_CURLOPTTYPE_LONG             0
#define BB_CURLOPTTYPE_OBJECTPOINT      10000
#define BB_CURLOPTTYPE_FUNCTIONPOINT    20000
#define BB_CURLOPTTYPE_OFF_T            30000

#define BB_CURLOPT_WRITEDATA            (BB_CURLOPTTYPE_OBJECTPOINT + 1)
#define BB_CURLOPT_URL                  (BB_CURLOPTTYPE_OBJECTPOINT + 2)
#define BB_CURLOPT_ERRORBUFFER          (BB_CURLOPTTYPE_OBJECTPOINT + 10)
#define BB_CURLOPT_WRITEFUNCTION        (BB_CURLOPTTYPE_FUNCTIONPOINT + 11)
#define BB_CURLOPT_POSTFIELDS           (BB_CURLOPTTYPE_OBJECTPOINT + 15)
#define BB_CURLOPT_LOW_SPEED_LIMIT      (BB_CURLOPTTYPE_LONG + 19)
#define BB_CURLOPT_LOW_SPEED_TIME       (BB_CURLOPTTYPE_LONG + 20)
#define BB_CURLOPT_HTTPHEADER           (BB_CURLOPTTYPE_OBJECTPOINT + 23)
#define BB_CURLOPT_CUSTOMREQUEST        (BB_CURLOPTTYPE_OBJECTPOINT + 36)
#define BB_CURLOPT_NOPROGRESS           (BB_CURLOPTTYPE_LONG + 43)
#define BB_CURLOPT_FOLLOWLOCATION       (BB_CURLOPTTYPE_LONG + 52)
#define BB_CURLOPT_XFERINFODATA         (BB_CURLOPTTYPE_OBJECTPOINT + 57)
#define BB_CURLOPT_NOSIGNAL             (BB_CURLOPTTYPE_LONG + 99)
#define BB_CURLOPT_POSTFIELDSIZE_LARGE  (BB_CURLOPTTYPE_OFF_T + 120)
#define BB_CURLOPT_TIMEOUT_MS           (BB_CURLOPTTYPE_LONG + 155)
#define BB_CURLOPT_CONNECTTIMEOUT_MS    (BB_CURLOPTTYPE_LONG + 156)
#define BB_CURLOPT_OPENSOCKETFUNCTION   (BB_CURLOPTTYPE_FUNCTIONPOINT + 163)
#define BB_CURLOPT_OPENSOCKETDATA       (BB_CURLOPTTYPE_OBJECTPOINT + 164)
#define BB_CURLOPT_CLOSESOCKETFUNCTION  (BB_CURLOPTTYPE_FUNCTIONPOINT + 208)
#define BB_CURLOPT_CLOSESOCKETDATA      (BB_CURLOPTTYPE_OBJECTPOINT + 209)
#define BB_CURLOPT_XFERINFOFUNCTION     (BB_CURLOPTTYPE_FUNCTIONPOINT + 219)

#define BB_CURLINFO_LONG                0x200000
#define BB_CURLINFO_RESPONSE_CODE       (BB_CURLINFO_LONG + 2)

typedef bb_CURLcode (*fn_curl_global_init)(long flags);
typedef bb_CURL *(*fn_curl_easy_init)(void);
typedef bb_CURLcode (*fn_curl_easy_setopt)(bb_CURL *curl, int option, ...);
typedef bb_CURLcode (*fn_curl_easy_perform)(bb_CURL *curl);
typedef bb_CURLcode (*fn_curl_easy_getinfo)(bb_CURL *curl, int info, ...);
typedef void (*fn_curl_easy_cleanup)(bb_CURL *curl);
typedef const char *(*fn_curl_easy_strerror)(bb_CURLcode code);
typedef struct bb_curl_slist *(*fn_curl_slist_append)(struct bb_curl_slist *list, const char *str);
typedef void (*fn_curl_slist_free_all)(struct bb_curl_slist *list);

struct bb_curl_api {
    void *dl;
    int ready;
    fn_curl_global_init    global_init;
    fn_curl_easy_init      easy_init;
    fn_curl_easy_setopt    easy_setopt;
    fn_curl_easy_perform   easy_perform;
    fn_curl_easy_getinfo   easy_getinfo;
    fn_curl_easy_cleanup   easy_cleanup;
    fn_curl_easy_strerror  easy_strerror;
    fn_curl_slist_append   slist_append;
    fn_curl_slist_free_all slist_free_all;
};

static pthread_once_t g_init_once = PTHREAD_ONCE_INIT;
static struct bb_curl_api g_curl;
static int g_wake_fd = -1;

static int bb_pipe_nonblock_cloexec(int p[2]) {
#ifdef __APPLE__
    if (pipe(p) != 0) {
        return -1;
    }
    for (int i = 0; i < 2; i++) {
        int fd_flags = fcntl(p[i], F_GETFD, 0);
        if (fd_flags < 0 || fcntl(p[i], F_SETFD, fd_flags | FD_CLOEXEC) < 0) {
            (void)close(p[0]);
            (void)close(p[1]);
            return -1;
        }
        int fl_flags = fcntl(p[i], F_GETFL, 0);
        if (fl_flags < 0 || fcntl(p[i], F_SETFL, fl_flags | O_NONBLOCK) < 0) {
            (void)close(p[0]);
            (void)close(p[1]);
            return -1;
        }
    }
    return 0;
#else
    return pipe2(p, O_NONBLOCK | O_CLOEXEC);
#endif
}

static int wake_create(void) {
#ifdef __APPLE__
    int fd = kqueue();
    if (fd >= 0) {
        int fl = fcntl(fd, F_GETFD, 0);
        if (fl >= 0) {
            (void)fcntl(fd, F_SETFD, fl | FD_CLOEXEC);
        }
    }
    return fd;
#else
    return epoll_create1(EPOLL_CLOEXEC);
#endif
}

static int wake_add(int wake_fd, int fd) {
#ifdef __APPLE__
    struct kevent kev;
    EV_SET(&kev, (uintptr_t)fd, EVFILT_READ, EV_ADD, 0, 0, NULL);
    return kevent(wake_fd, &kev, 1, NULL, 0, NULL);
#else
    struct epoll_event ev;
    ev.events = EPOLLIN;
    ev.data.fd = fd;
    return epoll_ctl(wake_fd, EPOLL_CTL_ADD, fd, &ev);
#endif
}

static void wake_del(int wake_fd, int fd) {
#ifdef __APPLE__
    struct kevent kev;
    EV_SET(&kev, (uintptr_t)fd, EVFILT_READ, EV_DELETE, 0, 0, NULL);
    (void)kevent(wake_fd, &kev, 1, NULL, 0, NULL);
#else
    (void)epoll_ctl(wake_fd, EPOLL_CTL_DEL, fd, NULL);
#endif
}

/* -------------------------------------------------------------------------- */
/* Concurrent job slot table                                                  */
/* -------------------------------------------------------------------------- */

#define NET_MAX_SLOTS 8

typedef struct {
    atomic_int refs;
    atomic_int cancel;
    atomic_int status; /* 0 while pending, >0 HTTP status, <0 error */
    atomic_int done;   /* 0 running, 1 EOF/cancelled, -2 transport error */

    int write_fd; /* Owned exclusively by worker thread. */

    pthread_mutex_t sock_mu;
    int sock_fd; /* Opened/closed exclusively by curl callbacks; shutdown() under sock_mu. */

    pthread_mutex_t err_mu;
    char err[BB_CURL_ERROR_SIZE];

    /* Request parameters (heap-owned and freed by worker thread). */
    char *method;
    char *url;
    char *headers;
    size_t headers_len;
    uint8_t *body;
    size_t body_len;
    int32_t timeout_ms;
} bb_net_job;

typedef struct {
    bb_net_job *job;
    int read_fd;
} bb_net_slot;

static pthread_mutex_t g_slots_mu = PTHREAD_MUTEX_INITIALIZER;
static bb_net_slot g_slots[NET_MAX_SLOTS];

static void init_slots_locked(void) {
    static int done = 0;
    if (done) {
        return;
    }
    for (int i = 0; i < NET_MAX_SLOTS; i++) {
        g_slots[i].job = NULL;
        g_slots[i].read_fd = -1;
    }
    done = 1;
}

static void net_init(void) {
    /* Ignore SIGPIPE so closing a pipe read end aborts the worker cleanly via EPIPE. */
    (void)signal(SIGPIPE, SIG_IGN);

    g_wake_fd = wake_create();

#ifdef __APPLE__
    const char *candidates[] = {
        "/usr/lib/libcurl.dylib",
        "libcurl.4.dylib",
        "libcurl.dylib",
        NULL
    };
#else
    const char *candidates[] = {
        "libcurl.so.4",
        "libcurl-gnutls.so.4",
        "libcurl.so",
        NULL
    };
#endif

    void *dl = NULL;
    for (int i = 0; candidates[i] != NULL; i++) {
        dl = dlopen(candidates[i], RTLD_LAZY | RTLD_LOCAL);
        if (dl != NULL) {
            break;
        }
    }

    if (dl == NULL) {
        return;
    }

    fn_curl_global_init    p_global_init    = NULL;
    fn_curl_easy_init      p_easy_init      = NULL;
    fn_curl_easy_setopt    p_easy_setopt    = NULL;
    fn_curl_easy_perform   p_easy_perform   = NULL;
    fn_curl_easy_getinfo   p_easy_getinfo   = NULL;
    fn_curl_easy_cleanup   p_easy_cleanup   = NULL;
    fn_curl_easy_strerror  p_easy_strerror  = NULL;
    fn_curl_slist_append   p_slist_append   = NULL;
    fn_curl_slist_free_all p_slist_free_all = NULL;

    *(void **)(&p_global_init)    = dlsym(dl, "curl_global_init");
    *(void **)(&p_easy_init)      = dlsym(dl, "curl_easy_init");
    *(void **)(&p_easy_setopt)    = dlsym(dl, "curl_easy_setopt");
    *(void **)(&p_easy_perform)   = dlsym(dl, "curl_easy_perform");
    *(void **)(&p_easy_getinfo)   = dlsym(dl, "curl_easy_getinfo");
    *(void **)(&p_easy_cleanup)   = dlsym(dl, "curl_easy_cleanup");
    *(void **)(&p_easy_strerror)  = dlsym(dl, "curl_easy_strerror");
    *(void **)(&p_slist_append)   = dlsym(dl, "curl_slist_append");
    *(void **)(&p_slist_free_all) = dlsym(dl, "curl_slist_free_all");

    if (!p_global_init || !p_easy_init || !p_easy_setopt || !p_easy_perform ||
        !p_easy_getinfo || !p_easy_cleanup || !p_easy_strerror ||
        !p_slist_append || !p_slist_free_all) {
        (void)dlclose(dl);
        return;
    }

    if (p_global_init(BB_CURL_GLOBAL_DEFAULT) != BB_CURLE_OK) {
        (void)dlclose(dl);
        return;
    }

    g_curl.dl             = dl;
    g_curl.global_init    = p_global_init;
    g_curl.easy_init      = p_easy_init;
    g_curl.easy_setopt    = p_easy_setopt;
    g_curl.easy_perform   = p_easy_perform;
    g_curl.easy_getinfo   = p_easy_getinfo;
    g_curl.easy_cleanup   = p_easy_cleanup;
    g_curl.easy_strerror  = p_easy_strerror;
    g_curl.slist_append   = p_slist_append;
    g_curl.slist_free_all = p_slist_free_all;
    g_curl.ready          = 1;
}

static void job_ref(bb_net_job *job) {
    (void)atomic_fetch_add_explicit(&job->refs, 1, __ATOMIC_RELAXED);
}

static void job_unref(bb_net_job *job) {
    if (atomic_fetch_sub_explicit(&job->refs, 1, __ATOMIC_ACQ_REL) == 1) {
        pthread_mutex_destroy(&job->sock_mu);
        pthread_mutex_destroy(&job->err_mu);
        free(job);
    }
}

static void set_job_error(bb_net_job *job, const char *msg) {
    if (msg == NULL) {
        return;
    }
    pthread_mutex_lock(&job->err_mu);
    size_t n = strlen(msg);
    if (n >= sizeof(job->err)) {
        n = sizeof(job->err) - 1;
    }
    memcpy(job->err, msg, n);
    job->err[n] = '\0';
    pthread_mutex_unlock(&job->err_mu);
}

static char *dup_cstr(const uint8_t *buf, size_t len) {
    char *s = (char *)malloc(len + 1);
    if (s == NULL) {
        return NULL;
    }
    if (len > 0 && buf != NULL) {
        memcpy(s, buf, len);
    }
    s[len] = '\0';
    return s;
}

/* -------------------------------------------------------------------------- */
/* libcurl callbacks                                                          */
/* -------------------------------------------------------------------------- */

static size_t write_cb(char *ptr, size_t size, size_t nmemb, void *userdata) {
    bb_net_job *job = (bb_net_job *)userdata;
    size_t total = size * nmemb;

    if (atomic_load_explicit(&job->cancel, __ATOMIC_ACQUIRE)) {
        return 0;
    }

    size_t written = 0;
    while (written < total) {
        if (atomic_load_explicit(&job->cancel, __ATOMIC_ACQUIRE)) {
            return 0;
        }
        ssize_t n = write(job->write_fd, ptr + written, total - written);
        if (n > 0) {
            written += (size_t)n;
            continue;
        }
        if (n < 0 && errno == EINTR) {
            continue;
        }
        if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            struct pollfd pfd;
            pfd.fd = job->write_fd;
            pfd.events = POLLOUT;
            pfd.revents = 0;
            (void)poll(&pfd, 1, 20);
            continue;
        }
        /* EPIPE (reader closed) or other fatal pipe error: abort curl immediately. */
        return 0;
    }

    return total;
}

static int xferinfo_cb(
    void *clientp,
    int64_t dltotal, int64_t dlnow,
    int64_t ultotal, int64_t ulnow
) {
    (void)dltotal;
    (void)dlnow;
    (void)ultotal;
    (void)ulnow;
    bb_net_job *job = (bb_net_job *)clientp;
    return atomic_load_explicit(&job->cancel, __ATOMIC_ACQUIRE) ? 1 : 0;
}

static bb_curl_socket_t opensocket_cb(
    void *clientp,
    int purpose,
    struct bb_curl_sockaddr *address
) {
    (void)purpose;
    bb_net_job *job = (bb_net_job *)clientp;

    if (atomic_load_explicit(&job->cancel, __ATOMIC_ACQUIRE)) {
        return BB_CURL_SOCKET_BAD;
    }

#ifdef SOCK_CLOEXEC
    int fd = socket(address->family, address->socktype | SOCK_CLOEXEC, address->protocol);
    if (fd < 0) {
        fd = socket(address->family, address->socktype, address->protocol);
        if (fd < 0) {
            return BB_CURL_SOCKET_BAD;
        }
        (void)fcntl(fd, F_SETFD, FD_CLOEXEC);
    }
#else
    int fd = socket(address->family, address->socktype, address->protocol);
    if (fd < 0) {
        return BB_CURL_SOCKET_BAD;
    }
    (void)fcntl(fd, F_SETFD, FD_CLOEXEC);
#endif

#ifdef SO_NOSIGPIPE
    int one = 1;
    (void)setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));
#endif

    pthread_mutex_lock(&job->sock_mu);
    if (atomic_load_explicit(&job->cancel, __ATOMIC_ACQUIRE)) {
        pthread_mutex_unlock(&job->sock_mu);
        (void)close(fd);
        return BB_CURL_SOCKET_BAD;
    }
    job->sock_fd = fd;
    pthread_mutex_unlock(&job->sock_mu);

    return (bb_curl_socket_t)fd;
}

static int closesocket_cb(void *clientp, bb_curl_socket_t item) {
    bb_net_job *job = (bb_net_job *)clientp;

    pthread_mutex_lock(&job->sock_mu);
    if (job->sock_fd == (int)item) {
        job->sock_fd = -1;
    }
    pthread_mutex_unlock(&job->sock_mu);

    (void)close((int)item);
    return 0;
}

/* -------------------------------------------------------------------------- */
/* Worker thread                                                              */
/* -------------------------------------------------------------------------- */

static struct bb_curl_slist *parse_headers(const char *headers, size_t len) {
    struct bb_curl_slist *list = NULL;
    if (headers == NULL || len == 0) {
        return NULL;
    }

    size_t pos = 0;
    while (pos < len) {
        size_t end = pos;
        while (end < len && headers[end] != '\n') {
            end++;
        }
        size_t line_end = end;
        while (line_end > pos && headers[line_end - 1] == '\r') {
            line_end--;
        }
        if (line_end > pos) {
            char *line = dup_cstr((const uint8_t *)(headers + pos), line_end - pos);
            if (line != NULL) {
                struct bb_curl_slist *next = g_curl.slist_append(list, line);
                free(line);
                if (next != NULL) {
                    list = next;
                }
            }
        }
        pos = end + 1;
    }

    return list;
}

static void *net_worker(void *arg) {
    bb_net_job *job = (bb_net_job *)arg;
    bb_CURL *easy = g_curl.easy_init();
    struct bb_curl_slist *slist = NULL;
    char errbuf[BB_CURL_ERROR_SIZE];
    errbuf[0] = '\0';

    if (easy == NULL) {
        set_job_error(job, "curl_easy_init failed");
        atomic_store_explicit(&job->status, -1, __ATOMIC_RELEASE);
        atomic_store_explicit(&job->done, -2, __ATOMIC_RELEASE);
        goto cleanup;
    }

    (void)g_curl.easy_setopt(easy, BB_CURLOPT_URL, job->url);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_NOSIGNAL, 1L);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_FOLLOWLOCATION, 1L);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_NOPROGRESS, 0L);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_ERRORBUFFER, errbuf);

    (void)g_curl.easy_setopt(easy, BB_CURLOPT_WRITEFUNCTION, write_cb);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_WRITEDATA, job);

    (void)g_curl.easy_setopt(easy, BB_CURLOPT_XFERINFOFUNCTION, xferinfo_cb);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_XFERINFODATA, job);

    (void)g_curl.easy_setopt(easy, BB_CURLOPT_OPENSOCKETFUNCTION, opensocket_cb);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_OPENSOCKETDATA, job);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_CLOSESOCKETFUNCTION, closesocket_cb);
    (void)g_curl.easy_setopt(easy, BB_CURLOPT_CLOSESOCKETDATA, job);

    if (job->timeout_ms > 0) {
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_TIMEOUT_MS, 0L);
        long stall_sec = 60L;
        if (job->timeout_ms < 60000) {
            stall_sec = (job->timeout_ms + 999) / 1000;
            if (stall_sec < 1L) {
                stall_sec = 1L;
            }
        }
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_LOW_SPEED_LIMIT, 1L);
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_LOW_SPEED_TIME, stall_sec);
        long connect_ms = job->timeout_ms < 15000 ? job->timeout_ms : 15000;
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_CONNECTTIMEOUT_MS, connect_ms);
    }

    if (job->method != NULL && job->method[0] != '\0') {
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_CUSTOMREQUEST, job->method);
    }

    if (job->body != NULL && job->body_len > 0) {
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_POSTFIELDS, job->body);
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_POSTFIELDSIZE_LARGE, (int64_t)job->body_len);
    }

    slist = parse_headers(job->headers, job->headers_len);
    if (slist != NULL) {
        (void)g_curl.easy_setopt(easy, BB_CURLOPT_HTTPHEADER, slist);
    }

    bb_CURLcode rc = g_curl.easy_perform(easy);

    long code = 0;
    (void)g_curl.easy_getinfo(easy, BB_CURLINFO_RESPONSE_CODE, &code);
    if (code > 0) {
        atomic_store_explicit(&job->status, (int32_t)code, __ATOMIC_RELEASE);
    }

    if (rc == BB_CURLE_OK || atomic_load_explicit(&job->cancel, __ATOMIC_ACQUIRE)) {
        atomic_store_explicit(&job->done, 1, __ATOMIC_RELEASE);
    } else {
        if (errbuf[0] != '\0') {
            set_job_error(job, errbuf);
        } else {
            set_job_error(job, g_curl.easy_strerror(rc));
        }
        if (code <= 0) {
            atomic_store_explicit(&job->status, -1, __ATOMIC_RELEASE);
        }
        atomic_store_explicit(&job->done, -2, __ATOMIC_RELEASE);
    }

cleanup:
    if (slist != NULL) {
        g_curl.slist_free_all(slist);
    }
    if (easy != NULL) {
        g_curl.easy_cleanup(easy);
    }

    free(job->method);
    free(job->url);
    free(job->headers);
    free(job->body);
    job->method = NULL;
    job->url = NULL;
    job->headers = NULL;
    job->body = NULL;

    if (job->write_fd >= 0) {
        (void)close(job->write_fd);
        job->write_fd = -1;
    }

    job_unref(job);
    return NULL;
}

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

int32_t sys_net_wake_fd(void) {
    (void)pthread_once(&g_init_once, net_init);
    return g_wake_fd;
}

int32_t sys_net_open(
    const uint8_t *method,  size_t method_len,
    const uint8_t *url,     size_t url_len,
    const uint8_t *headers, size_t headers_len,
    const uint8_t *body,    size_t body_len,
    int32_t timeout_ms
) {
    (void)pthread_once(&g_init_once, net_init);
    if (!g_curl.ready || g_wake_fd < 0 || url == NULL || url_len == 0) {
        return -1;
    }

    bb_net_job *job = (bb_net_job *)calloc(1, sizeof(bb_net_job));
    if (job == NULL) {
        return -1;
    }

    atomic_init(&job->refs, 2); /* 1 for slot table, 1 for worker thread. */
    atomic_init(&job->cancel, 0);
    atomic_init(&job->status, 0);
    atomic_init(&job->done, 0);
    job->write_fd = -1;
    job->sock_fd = -1;
    pthread_mutex_init(&job->sock_mu, NULL);
    pthread_mutex_init(&job->err_mu, NULL);
    job->timeout_ms = timeout_ms;

    job->method = (method != NULL && method_len > 0) ? dup_cstr(method, method_len) : dup_cstr((const uint8_t *)"GET", 3);
    job->url = dup_cstr(url, url_len);
    if (headers != NULL && headers_len > 0) {
        job->headers = dup_cstr(headers, headers_len);
        job->headers_len = headers_len;
    }
    if (body != NULL && body_len > 0) {
        job->body = (uint8_t *)malloc(body_len);
        if (job->body != NULL) {
            memcpy(job->body, body, body_len);
            job->body_len = body_len;
        }
    }

    if (job->method == NULL || job->url == NULL ||
        (headers_len > 0 && headers != NULL && job->headers == NULL) ||
        (body_len > 0 && body != NULL && job->body == NULL)) {
        free(job->method);
        free(job->url);
        free(job->headers);
        free(job->body);
        pthread_mutex_destroy(&job->sock_mu);
        pthread_mutex_destroy(&job->err_mu);
        free(job);
        return -1;
    }

    int p[2] = {-1, -1};
    if (bb_pipe_nonblock_cloexec(p) != 0) {
        free(job->method);
        free(job->url);
        free(job->headers);
        free(job->body);
        pthread_mutex_destroy(&job->sock_mu);
        pthread_mutex_destroy(&job->err_mu);
        free(job);
        return -1;
    }

    job->write_fd = p[1];

    pthread_mutex_lock(&g_slots_mu);
    init_slots_locked();
    int slot_idx = -1;
    for (int i = 0; i < NET_MAX_SLOTS; i++) {
        if (g_slots[i].job == NULL) {
            slot_idx = i;
            break;
        }
    }
    if (slot_idx < 0) {
        pthread_mutex_unlock(&g_slots_mu);
        (void)close(p[0]);
        (void)close(p[1]);
        free(job->method);
        free(job->url);
        free(job->headers);
        free(job->body);
        pthread_mutex_destroy(&job->sock_mu);
        pthread_mutex_destroy(&job->err_mu);
        free(job);
        return -1;
    }

    if (wake_add(g_wake_fd, p[0]) != 0) {
        pthread_mutex_unlock(&g_slots_mu);
        (void)close(p[0]);
        (void)close(p[1]);
        free(job->method);
        free(job->url);
        free(job->headers);
        free(job->body);
        pthread_mutex_destroy(&job->sock_mu);
        pthread_mutex_destroy(&job->err_mu);
        free(job);
        return -1;
    }

    g_slots[slot_idx].job = job;
    g_slots[slot_idx].read_fd = p[0];
    pthread_mutex_unlock(&g_slots_mu);

    pthread_attr_t attr;
    pthread_attr_init(&attr);
    pthread_attr_setdetachstate(&attr, PTHREAD_CREATE_DETACHED);
    pthread_t th;
    int prc = pthread_create(&th, &attr, net_worker, job);
    pthread_attr_destroy(&attr);

    if (prc != 0) {
        pthread_mutex_lock(&g_slots_mu);
        g_slots[slot_idx].job = NULL;
        g_slots[slot_idx].read_fd = -1;
        pthread_mutex_unlock(&g_slots_mu);

        wake_del(g_wake_fd, p[0]);
        (void)close(p[0]);
        (void)close(p[1]);
        free(job->method);
        free(job->url);
        free(job->headers);
        free(job->body);
        pthread_mutex_destroy(&job->sock_mu);
        pthread_mutex_destroy(&job->err_mu);
        free(job);
        return -1;
    }

    return (int32_t)slot_idx;
}

int32_t sys_net_status(int32_t h) {
    if (h < 0 || h >= NET_MAX_SLOTS) {
        return -1;
    }

    pthread_mutex_lock(&g_slots_mu);
    init_slots_locked();
    bb_net_job *job = g_slots[h].job;
    if (job != NULL) {
        job_ref(job);
    }
    pthread_mutex_unlock(&g_slots_mu);

    if (job == NULL) {
        return -1;
    }
    int32_t st = atomic_load_explicit(&job->status, __ATOMIC_ACQUIRE);
    job_unref(job);
    return st;
}

int32_t sys_net_read(int32_t h, uint8_t *buf, size_t len) {
    if (h < 0 || h >= NET_MAX_SLOTS || buf == NULL || len == 0) {
        return -2;
    }

    pthread_mutex_lock(&g_slots_mu);
    init_slots_locked();
    bb_net_job *job = g_slots[h].job;
    int read_fd = g_slots[h].read_fd;
    if (job != NULL) {
        job_ref(job);
    }
    pthread_mutex_unlock(&g_slots_mu);

    if (job == NULL || read_fd < 0) {
        if (job != NULL) {
            job_unref(job);
        }
        return -2;
    }

    ssize_t n = read(read_fd, buf, len);
    int32_t result;
    if (n > 0) {
        result = (int32_t)n;
    } else if (n == 0) {
        int32_t done = atomic_load_explicit(&job->done, __ATOMIC_ACQUIRE);
        result = (done < 0) ? -2 : -1;
    } else if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
        result = 0;
    } else {
        result = -2;
    }

    job_unref(job);
    return result;
}

int32_t sys_net_error(int32_t h, uint8_t *buf, size_t len) {
    if (h < 0 || h >= NET_MAX_SLOTS || buf == NULL || len == 0) {
        return 0;
    }

    pthread_mutex_lock(&g_slots_mu);
    init_slots_locked();
    bb_net_job *job = g_slots[h].job;
    if (job != NULL) {
        job_ref(job);
    }
    pthread_mutex_unlock(&g_slots_mu);

    if (job == NULL) {
        return 0;
    }

    pthread_mutex_lock(&job->err_mu);
    size_t n = strlen(job->err);
    if (n > len) {
        n = len;
    }
    if (n > 0) {
        memcpy(buf, job->err, n);
    }
    pthread_mutex_unlock(&job->err_mu);

    job_unref(job);
    return (int32_t)n;
}

void sys_net_close(int32_t h) {
    if (h < 0 || h >= NET_MAX_SLOTS) {
        return;
    }

    pthread_mutex_lock(&g_slots_mu);
    init_slots_locked();
    bb_net_job *job = g_slots[h].job;
    int read_fd = g_slots[h].read_fd;
    g_slots[h].job = NULL;
    g_slots[h].read_fd = -1;
    pthread_mutex_unlock(&g_slots_mu);

    if (job == NULL) {
        return;
    }

    atomic_store_explicit(&job->cancel, 1, __ATOMIC_RELEASE);

    pthread_mutex_lock(&job->sock_mu);
    if (job->sock_fd >= 0) {
        (void)shutdown(job->sock_fd, SHUT_RDWR);
    }
    pthread_mutex_unlock(&job->sock_mu);

    if (read_fd >= 0) {
        if (g_wake_fd >= 0) {
            wake_del(g_wake_fd, read_fd);
        }
        (void)close(read_fd);
    }

    job_unref(job);
}
