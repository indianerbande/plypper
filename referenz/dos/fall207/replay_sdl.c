/* Send a recorded sequence through the SDL2 event loop of the DOS reference process. */
#include <SDL.h>
#include <dlfcn.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

static int await_phase(const char *path, int expected) {
    for (int i = 0; i < 1000; i++) {
        FILE *file = fopen(path, "r");
        if (file) {
            int phase = 0;
            int matched = fscanf(file, "%d", &phase) == 1 && phase == expected;
            fclose(file);
            if (matched) {
                return 1;
            }
        }
        usleep(10000);
    }
    return 0;
}

static void *queue_events(void *unused) {
    (void)unused;
    SDL_Window *(*window_by_id)(Uint32) = dlsym(RTLD_DEFAULT, "SDL_GetWindowFromID");
    void (*window_size)(SDL_Window *, int *, int *) = dlsym(RTLD_DEFAULT, "SDL_GetWindowSize");
    int (*push)(SDL_Event *) = dlsym(RTLD_DEFAULT, "SDL_PushEvent");
    const char *path = getenv("DOS_POINTER_GO");
    const char *ack = getenv("DOS_POINTER_ACK");
    const char *sequence = getenv("DOS_POINTER_STEPS");
    if (!window_by_id || !window_size || !push || !path || !ack || !sequence) {
        fputs("Unavailable SDL2 functions or missing replay parameters\n", stderr);
        return NULL;
    }

    FILE *steps = fopen(sequence, "r");
    if (!steps) {
        return NULL;
    }
    int x, y, button, down, phase = 0;
    while (fscanf(steps, "%d %d %d %d", &x, &y, &button, &down) == 4) {
        if (!await_phase(path, ++phase)) {
            break;
        }
        SDL_Window *window = window_by_id(1);
        if (!window) {
            break;
        }
        if (phase == 1) {
            SDL_Event focus = {0};
            focus.type = SDL_WINDOWEVENT;
            focus.window.windowID = 1;
            focus.window.event = SDL_WINDOWEVENT_FOCUS_GAINED;
            push(&focus);
        }
        int width, height;
        window_size(window, &width, &height);
        SDL_Event event = {0};
        if (button) {
            event.type = down ? SDL_MOUSEBUTTONDOWN : SDL_MOUSEBUTTONUP;
            event.button.windowID = 1;
            event.button.x = width * x / 100;
            event.button.y = height * y / 100;
            event.button.button = button;
            event.button.state = down ? SDL_PRESSED : SDL_RELEASED;
            event.button.clicks = 1;
        } else {
            event.type = SDL_MOUSEMOTION;
            event.motion.windowID = 1;
            event.motion.x = width * x / 100;
            event.motion.y = height * y / 100;
            event.motion.xrel = 128;
            event.motion.yrel = -64;
        }
        if (push(&event) != 1) {
            break;
        }
        // Give the DOS mouse interrupt time to run before the guest reads the state.
        usleep(140000);
        FILE *done = fopen(ack, "w");
        if (!done) {
            break;
        }
        fprintf(done, "%2d", phase);
        fclose(done);
    }
    fclose(steps);
    return NULL;
}

__attribute__((constructor))
static void start_test(void) {
    if (!getenv("DOS_POINTER_GO")) {
        return;
    }
    pthread_t thread;
    if (pthread_create(&thread, NULL, queue_events, NULL) == 0) {
        pthread_detach(thread);
    }
}
