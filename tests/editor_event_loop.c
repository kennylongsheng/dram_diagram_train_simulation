#define main viewer_main
#include "../src/grid_window.c"
#undef main

#include <assert.h>

static Uint32 SDLCALL post_clicks(void *userdata, SDL_TimerID timer, Uint32 interval) {
    (void)userdata; (void)timer; (void)interval;
    static int step = 0;
    SDL_Event event = {0};
    if (step < 2) {
        event.type = SDL_EVENT_MOUSE_BUTTON_DOWN;
        event.button.button = SDL_BUTTON_LEFT;
        event.button.x = step == 0 ? 75.0f : 1226.0f;
        event.button.y = step == 0 ? 56.0f : 800.0f;
    } else {
        event.type = SDL_EVENT_QUIT;
    }
    ++step;
    assert(SDL_PushEvent(&event));
    return step < 3 ? 400 : 0;
}

int main(void) {
    assert(SDL_AddTimer(1000, post_clicks, NULL));
    char *argv[] = {"grid_window", NULL};
    assert(viewer_main(1, argv) == 0);
    SDL_Surface *bmp = SDL_LoadBMP("eye_diagrams/A.bmp");
    assert(bmp && bmp->w == 128 && bmp->h == 64);
    Uint8 r, g, b, a;
    assert(SDL_ReadSurfacePixel(bmp, 0, 0, &r, &g, &b, &a));
    assert(r == 0 && g == 0 && b == 0);  /* saved click reversed green */
    SDL_DestroySurface(bmp);
    puts("actual SDL event loop clicked a cell and saved the BMP");
    return 0;
}
