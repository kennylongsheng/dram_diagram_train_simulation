#define main viewer_main
#include "../src/grid_window.c"
#undef main

#include <assert.h>
#include <string.h>

static void expect_rgb(SDL_Surface *surface, int x, int y,
                       Uint8 red, Uint8 green, Uint8 blue) {
    Uint8 r, g, b, a;
    assert(SDL_ReadSurfacePixel(surface, x, y, &r, &g, &b, &a));
    assert(r == red && g == green && b == blue);
}

int main(void) {
    assert(SDL_Init(SDL_INIT_VIDEO));
    SDL_Window *window = NULL;
    SDL_Renderer *renderer = NULL;
    assert(SDL_CreateWindowAndRenderer("grid editor test", 1500, 820,
                                      SDL_WINDOW_HIDDEN, &window, &renderer));
    EyeFiles eyes = {0};
    scan_files(&eyes, renderer);
    assert(eyes.count == 2 && eyes.selected == 0 && eyes.grid);
    assert(eyes.grid->w == 128 && eyes.grid->h == 64);
    SDL_Surface *disk = SDL_LoadBMP("eye_diagrams/A.bmp");
    assert(disk && disk->w == 2560 && disk->h == 1280);
    SDL_DestroySurface(disk);

    handle_click(&eyes, renderer, 75.0f, 56.0f, 1500, 820);
    assert(eyes.dirty);
    expect_rgb(eyes.grid, 0, 0, 0, 255, 0);  /* Vref 63 */
    disk = SDL_LoadBMP("eye_diagrams/A.bmp");
    assert(disk && disk->w == 2560);  /* click did not write the file */
    SDL_DestroySurface(disk);
    draw_frame(renderer, &eyes);
    SDL_Surface *frame = SDL_RenderReadPixels(renderer, NULL);
    assert(frame);
    expect_rgb(frame, 75, 56, 0, 255, 0);
    SDL_DestroySurface(frame);

    handle_click(&eyes, renderer, 1422, 800, 1500, 820);  /* Next discards edits */
    assert(eyes.selected == 1 && !eyes.dirty);
    disk = SDL_LoadBMP("eye_diagrams/A.bmp");
    assert(disk && disk->w == 2560);  /* navigation did not save A */
    SDL_DestroySurface(disk);
    handle_click(&eyes, renderer, 75.0f, 56.0f, 1500, 820);  /* edit B */
    assert(eyes.dirty);
    handle_click(&eyes, renderer, 1324, 800, 1500, 820);  /* Prev discards B */
    assert(eyes.selected == 0 && !eyes.dirty);
    expect_rgb(eyes.grid, 0, 0, 0, 0, 0);  /* edit was discarded */
    handle_click(&eyes, renderer, 75.0f, 56.0f, 1500, 820);
    assert(eyes.dirty);
    scan_files(&eyes, renderer);
    assert(eyes.selected == 0 && eyes.dirty);
    handle_click(&eyes, renderer, 0, 0, 1500, 820);
    expect_rgb(eyes.grid, 0, 0, 0, 255, 0);
    handle_click(&eyes, renderer, 1470, 770, 1500, 820);
    expect_rgb(eyes.grid, 127, 63, 0, 0, 0);
    handle_click(&eyes, renderer, 75.0f, 56.0f, 1500, 820);
    expect_rgb(eyes.grid, 0, 0, 0, 0, 0);
    handle_click(&eyes, renderer, 75.0f, 56.0f, 1500, 820);
    expect_rgb(eyes.grid, 0, 0, 0, 255, 0);
    handle_click(&eyes, renderer, 1464.0f, 764.0f, 1500, 820);
    expect_rgb(eyes.grid, 127, 63, 0, 255, 0);  /* Vref 0 */
    handle_click(&eyes, renderer, 425.0f, 210.0f, 1000, 600);
    expect_rgb(eyes.grid, 50, 20, 0, 255, 0);  /* resized window geometry */

    char *normal_name = eyes.names[0];
    eyes.names[0] = SDL_strdup("missing/A.bmp");
    assert(!save_selected(&eyes) && eyes.dirty);  /* failed save keeps original */
    SDL_free(eyes.names[0]);
    eyes.names[0] = normal_name;
    disk = SDL_LoadBMP("eye_diagrams/A.bmp");
    assert(disk && disk->w == 2560);
    SDL_DestroySurface(disk);

    handle_click(&eyes, renderer, 1226, 800, 1500, 820);  /* Save button */
    assert(!eyes.dirty);
    disk = SDL_LoadBMP("eye_diagrams/A.bmp");
    assert(disk && disk->w == 128 && disk->h == 64);
    expect_rgb(disk, 0, 0, 0, 255, 0);
    expect_rgb(disk, 127, 63, 0, 255, 0);
    expect_rgb(disk, 1, 0, 0, 0, 0);
    SDL_DestroySurface(disk);
    switch_file(&eyes, renderer, 1);
    assert(eyes.selected == 1);
    SDL_DestroySurface(eyes.grid);
    SDL_DestroyTexture(eyes.texture);
    free_names(&eyes);
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    puts("grid clicks, navigation discards unsaved edits, Save overwrite, and switching passed");
    return 0;
}
