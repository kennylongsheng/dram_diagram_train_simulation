#include <SDL3/SDL.h>
#include <stdio.h>
#include <stdlib.h>

#define DELAY_COUNT 128
#define VREF_COUNT 64
#define WINDOW_W 1500
#define WINDOW_H 820
#define GRID_LEFT 70
#define GRID_TOP 50
#define GRID_RIGHT_MARGIN 30
#define GRID_BOTTOM_MARGIN 50
#define EYE_DIR "eye_diagrams"

typedef struct {
    char **names;
    size_t count;
    size_t selected;
    SDL_Texture *texture;
    char message[160];
} EyeFiles;

static void free_names(EyeFiles *eyes) {
    for (size_t i = 0; i < eyes->count; ++i) SDL_free(eyes->names[i]);
    SDL_free(eyes->names);
    eyes->names = NULL;
    eyes->count = 0;
    eyes->selected = 0;
}

static SDL_EnumerationResult SDLCALL collect_bmp(void *userdata, const char *dir,
                                                    const char *name) {
    (void)dir;
    EyeFiles *eyes = userdata;
    const char *extension = SDL_strrchr(name, '.');
    if (!extension || SDL_strcasecmp(extension, ".bmp") != 0) return SDL_ENUM_CONTINUE;
    char **list = SDL_realloc(eyes->names, (eyes->count + 1) * sizeof(*list));
    if (!list) return SDL_ENUM_FAILURE;
    eyes->names = list;
    list[eyes->count] = SDL_strdup(name);
    if (!list[eyes->count]) return SDL_ENUM_FAILURE;
    eyes->count++;
    return SDL_ENUM_CONTINUE;
}

static int compare_names(const void *a, const void *b) {
    const char *first = *(const char * const *)a;
    const char *second = *(const char * const *)b;
    int result = SDL_strcasecmp(first, second);
    return result ? result : SDL_strcmp(first, second);
}

static void load_selected(EyeFiles *eyes, SDL_Renderer *renderer) {
    if (!eyes->count) return;
    char path[1024];
    int length = SDL_snprintf(path, sizeof path, "%s/%s", EYE_DIR,
                              eyes->names[eyes->selected]);
    SDL_Surface *surface = length >= 0 && length < (int)sizeof path ? SDL_LoadBMP(path) : NULL;
    SDL_Texture *texture = surface ? SDL_CreateTextureFromSurface(renderer, surface) : NULL;
    SDL_DestroySurface(surface);
    SDL_DestroyTexture(eyes->texture);
    eyes->texture = texture;
    if (texture) {
        SDL_SetTextureScaleMode(texture, SDL_SCALEMODE_NEAREST);
        SDL_snprintf(eyes->message, sizeof eyes->message, "%zu/%zu: %.90s",
                     eyes->selected + 1, eyes->count, eyes->names[eyes->selected]);
    } else {
        SDL_snprintf(eyes->message, sizeof eyes->message, "Cannot load: %.90s",
                     eyes->names[eyes->selected]);
        fprintf(stderr, "%s: %s\n", eyes->message, SDL_GetError());
    }
}

static void scan_files(EyeFiles *eyes, SDL_Renderer *renderer) {
    char *previous = eyes->count ? SDL_strdup(eyes->names[eyes->selected]) : NULL;
    free_names(eyes);
    bool ok = SDL_EnumerateDirectory(EYE_DIR, collect_bmp, eyes);
    if (!ok) {
        fprintf(stderr, "Could not scan %s: %s\n", EYE_DIR, SDL_GetError());
        free_names(eyes);
    }
    if (eyes->count) {
        qsort(eyes->names, eyes->count, sizeof(*eyes->names), compare_names);
        if (previous) {
            for (size_t i = 0; i < eyes->count; ++i) {
                if (SDL_strcmp(previous, eyes->names[i]) == 0) {
                    eyes->selected = i;
                    break;
                }
            }
        }
        load_selected(eyes, renderer);
    } else {
        SDL_DestroyTexture(eyes->texture);
        eyes->texture = NULL;
        SDL_snprintf(eyes->message, sizeof eyes->message,
                     "No BMP files. Add one to %s/ and press R.", EYE_DIR);
    }
    SDL_free(previous);
}

static void switch_file(EyeFiles *eyes, SDL_Renderer *renderer, int direction) {
    if (!eyes->count) return;
    if (direction > 0) eyes->selected = (eyes->selected + 1) % eyes->count;
    else eyes->selected = (eyes->selected + eyes->count - 1) % eyes->count;
    load_selected(eyes, renderer);
}

static void draw_button(SDL_Renderer *renderer, float x, float y, const char *label) {
    SDL_FRect box = {x, y, 88, 26};
    SDL_SetRenderDrawColor(renderer, 48, 67, 84, 255);
    SDL_RenderFillRect(renderer, &box);
    SDL_SetRenderDrawColor(renderer, 185, 205, 225, 255);
    SDL_RenderRect(renderer, &box);
    SDL_RenderDebugText(renderer, x + 28, y + 9, label);
}

/* A cell represents one integer delay/Vref setting. BMP bottom row is Vref 0. */
static void draw_frame(SDL_Renderer *renderer, const EyeFiles *eyes) {
    int width, height;
    if (!SDL_GetRenderOutputSize(renderer, &width, &height)) return;
    float left = GRID_LEFT, top = GRID_TOP;
    float right = (float)(width - GRID_RIGHT_MARGIN);
    float bottom = (float)(height - GRID_BOTTOM_MARGIN);
    float cell_w = (right - left) / DELAY_COUNT;
    float cell_h = (bottom - top) / VREF_COUNT;

    SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255);
    SDL_RenderClear(renderer);
    if (eyes->texture) {
        SDL_FRect area = {left, top, right - left, bottom - top};
        SDL_RenderTexture(renderer, eyes->texture, NULL, &area);
    }
    SDL_SetRenderDrawColor(renderer, 225, 232, 240, 255);
    SDL_RenderDebugText(renderer, left, 8, "Delay tap (X: 0-127)");
    SDL_RenderDebugText(renderer, 330, 8, eyes->message);
    SDL_RenderDebugText(renderer, 12, 33, "Vref");
    SDL_RenderDebugText(renderer, left, (float)(height - 24),
                        "Vref increases upward | Left/Right: switch BMP | R: reload | Esc: quit");

    for (int i = 0; i <= DELAY_COUNT; ++i) {
        bool major = i % 16 == 0 || i == DELAY_COUNT;
        SDL_SetRenderDrawColor(renderer, major ? 112 : 52,
                               major ? 148 : 69, major ? 180 : 90, 255);
        float x = left + i * cell_w;
        SDL_RenderLine(renderer, x, top, x, bottom);
    }
    for (int i = 0; i <= VREF_COUNT; ++i) {
        bool major = i % 8 == 0;
        SDL_SetRenderDrawColor(renderer, major ? 112 : 52,
                               major ? 148 : 69, major ? 180 : 90, 255);
        float y = top + i * cell_h;
        SDL_RenderLine(renderer, left, y, right, y);
    }

    SDL_SetRenderDrawColor(renderer, 225, 232, 240, 255);
    for (int i = 0; i < DELAY_COUNT; ++i) {
        if (i % 16 != 0 && i != DELAY_COUNT - 1) continue;
        char label[8];
        SDL_snprintf(label, sizeof label, "%d", i);
        float middle = left + (i + 0.5f) * cell_w;
        SDL_RenderDebugText(renderer, middle - (float)SDL_strlen(label) * 4, 32, label);
    }
    for (int vref = 0; vref < VREF_COUNT; ++vref) {
        if (vref % 8 != 0 && vref != VREF_COUNT - 1) continue;
        char label[8];
        SDL_snprintf(label, sizeof label, "%d", vref);
        float middle = top + (VREF_COUNT - 1 - vref + 0.5f) * cell_h;
        SDL_RenderDebugText(renderer, 42, middle - 4, label);
    }
    draw_button(renderer, (float)(width - 220), (float)(height - 34), "Prev");
    draw_button(renderer, (float)(width - 122), (float)(height - 34), "Next");
}

int main(int argc, char **argv) {
    const char *snapshot = NULL;
    long requested_index = -1;
    if (argc >= 3 && SDL_strcmp(argv[1], "--snapshot") == 0) {
        snapshot = argv[2];
        if (argc == 5 && SDL_strcmp(argv[3], "--index") == 0) {
            char *end;
            requested_index = SDL_strtol(argv[4], &end, 10);
            if (*end || requested_index < 0) requested_index = -2;
        } else if (argc != 3) requested_index = -2;
    } else if (argc != 1) requested_index = -2;
    if (requested_index == -2) {
        fprintf(stderr, "Usage: %s [--snapshot output.png [--index N]]\n", argv[0]);
        return 2;
    }
    if (!SDL_Init(SDL_INIT_VIDEO)) {
        fprintf(stderr, "SDL init failed: %s\n", SDL_GetError());
        return 1;
    }
    SDL_Window *window = NULL;
    SDL_Renderer *renderer = NULL;
    if (!SDL_CreateWindowAndRenderer("DRAM grid | Delay 0-127 | Vref 0-63",
                                     WINDOW_W, WINDOW_H,
                                     snapshot ? SDL_WINDOW_HIDDEN : SDL_WINDOW_RESIZABLE,
                                     &window, &renderer)) {
        fprintf(stderr, "Window creation failed: %s\n", SDL_GetError());
        SDL_Quit();
        return 1;
    }
    SDL_SetWindowMinimumSize(window, 800, 450);
    EyeFiles eyes = {0};
    scan_files(&eyes, renderer);
    int status = 0;
    if (requested_index >= 0) {
        if ((size_t)requested_index >= eyes.count) {
            fprintf(stderr, "BMP index %ld is out of range (found %zu).\n",
                    requested_index, eyes.count);
            status = 2;
        } else {
            eyes.selected = (size_t)requested_index;
            load_selected(&eyes, renderer);
        }
    }
    if (status == 0) draw_frame(renderer, &eyes);
    if (status == 0 && snapshot) {
        SDL_Surface *surface = SDL_RenderReadPixels(renderer, NULL);
        if (!surface || !SDL_SavePNG(surface, snapshot)) {
            fprintf(stderr, "Snapshot failed: %s\n", SDL_GetError());
            status = 1;
        }
        SDL_DestroySurface(surface);
    } else if (status == 0) {
        SDL_RenderPresent(renderer);
        bool running = true;
        while (running) {
            SDL_Event event;
            if (!SDL_WaitEvent(&event)) continue;
            do {
                if (event.type == SDL_EVENT_QUIT ||
                    (event.type == SDL_EVENT_KEY_DOWN && event.key.key == SDLK_ESCAPE)) {
                    running = false;
                } else if (event.type == SDL_EVENT_KEY_DOWN && !event.key.repeat) {
                    if (event.key.key == SDLK_LEFT) switch_file(&eyes, renderer, -1);
                    if (event.key.key == SDLK_RIGHT) switch_file(&eyes, renderer, 1);
                    if (event.key.key == SDLK_R) scan_files(&eyes, renderer);
                } else if (event.type == SDL_EVENT_MOUSE_BUTTON_DOWN &&
                           event.button.button == SDL_BUTTON_LEFT) {
                    int width, height;
                    if (SDL_GetRenderOutputSize(renderer, &width, &height) &&
                        event.button.y >= height - 34 && event.button.y < height - 8) {
                        if (event.button.x >= width - 220 && event.button.x < width - 132)
                            switch_file(&eyes, renderer, -1);
                        if (event.button.x >= width - 122 && event.button.x < width - 34)
                            switch_file(&eyes, renderer, 1);
                    }
                }
            } while (SDL_PollEvent(&event));
            if (running) {
                draw_frame(renderer, &eyes);
                SDL_RenderPresent(renderer);
            }
        }
    }
    SDL_DestroyTexture(eyes.texture);
    free_names(&eyes);
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return status;
}
