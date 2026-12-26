#ifndef BLOODBOT_SYS_H
#define BLOODBOT_SYS_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Event bitmask constants returned by sys_wait / sys_pending_events. */
#define SYS_EV_STDIN  1
#define SYS_EV_NET    2
#define SYS_EV_RESIZE 4
#define SYS_EV_QUIT   8
#define SYS_EV_CONT   16

/* Terminal and event-loop primitives (csrc/term.c). */
int32_t sys_term_is_tty(void);
int32_t sys_term_size(void);
int32_t sys_term_raw(void);
void    sys_term_cook(void);
int32_t sys_term_read(uint8_t *buf, size_t len);
int32_t sys_term_write(const uint8_t *buf, size_t len);
int32_t sys_wait(int32_t timeout_ms);
int32_t sys_pending_events(void);
void    sys_term_cleanup(void);

/* Async streaming HTTP primitives via epoll + dlopen(libcurl) (csrc/net.c). */
int32_t sys_net_wake_fd(void);
int32_t sys_net_open(
    const uint8_t *method,  size_t method_len,
    const uint8_t *url,     size_t url_len,
    const uint8_t *headers, size_t headers_len,
    const uint8_t *body,    size_t body_len,
    int32_t timeout_ms
);
int32_t sys_net_status(int32_t h);
int32_t sys_net_read(int32_t h, uint8_t *buf, size_t len);
int32_t sys_net_error(int32_t h, uint8_t *buf, size_t len);
void    sys_net_close(int32_t h);

#ifdef __cplusplus
}
#endif

#endif /* BLOODBOT_SYS_H */
