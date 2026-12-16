#include <SDL2/SDL.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define SCREEN_W 640
#define SCREEN_H 480
#define AUTO_EXIT_MS 15000u

typedef struct {
    char ch;
    uint8_t rows[7];
} Glyph;

/* Fuente bitmap 5x7 integrada: no necesita fuentes ni SDL_ttf. */
static const Glyph glyphs[] = {
    {'A', {14, 17, 17, 31, 17, 17, 17}},
    {'B', {30, 17, 17, 30, 17, 17, 30}},
    {'H', {17, 17, 17, 31, 17, 17, 17}},
    {'L', {16, 16, 16, 16, 16, 16, 31}},
    {'M', {17, 27, 21, 21, 17, 17, 17}},
    {'N', {17, 25, 25, 21, 19, 19, 17}},
    {'O', {14, 17, 17, 17, 17, 17, 14}},
    {'P', {30, 17, 17, 30, 16, 16, 16}},
    {'S', {15, 16, 16, 14, 1, 1, 30}},
    {'T', {31, 4, 4, 4, 4, 4, 4}},
    {'U', {17, 17, 17, 17, 17, 17, 14}},
    {'a', {0, 14, 1, 15, 17, 15, 0}},
    {'d', {1, 15, 17, 17, 17, 15, 1}},
    {'l', {12, 4, 4, 4, 4, 4, 14}},
    {'n', {0, 30, 17, 17, 17, 17, 17}},
    {'o', {0, 14, 17, 17, 17, 14, 0}},
    {'u', {0, 17, 17, 17, 19, 13, 0}},
    {' ', {0, 0, 0, 0, 0, 0, 0}},
};

static const uint8_t *glyph_for(char ch) {
    size_t i;
    for (i = 0; i < sizeof(glyphs) / sizeof(glyphs[0]); ++i) {
        if (glyphs[i].ch == ch) return glyphs[i].rows;
    }
    return glyphs[sizeof(glyphs) / sizeof(glyphs[0]) - 1].rows;
}

static void draw_text(SDL_Renderer *renderer, SDL_Surface *surface,
                      const char *text, int y, int scale,
                      uint8_t red, uint8_t green, uint8_t blue) {
    const int advance = 6 * scale;
    const int width = (int)strlen(text) * advance - scale;
    int x = (SCREEN_W - width) / 2;
    size_t i;

    if (renderer) SDL_SetRenderDrawColor(renderer, red, green, blue, 255);
    for (i = 0; text[i] != '\0'; ++i) {
        const uint8_t *rows = glyph_for(text[i]);
        int row, col;
        for (row = 0; row < 7; ++row) {
            for (col = 0; col < 5; ++col) {
                if ((rows[row] & (1u << (4 - col))) == 0) continue;
                SDL_Rect pixel = {x + col * scale, y + row * scale, scale, scale};
                if (renderer) {
                    SDL_RenderFillRect(renderer, &pixel);
                } else if (surface) {
                    Uint32 color = SDL_MapRGB(surface->format, red, green, blue);
                    SDL_FillRect(surface, &pixel, color);
                }
            }
        }
        x += advance;
    }
}

static void draw_frame(SDL_Renderer *renderer, SDL_Surface *surface,
                       SDL_Window *window) {
    const uint8_t bg_r = 10, bg_g = 17, bg_b = 31;
    const uint8_t accent_r = 56, accent_g = 210, accent_b = 220;
    if (renderer) {
        SDL_SetRenderDrawColor(renderer, bg_r, bg_g, bg_b, 255);
        SDL_RenderClear(renderer);
        SDL_SetRenderDrawColor(renderer, 30, 48, 66, 255);
        SDL_Rect top = {20, 20, SCREEN_W - 40, 2};
        SDL_Rect bottom = {20, SCREEN_H - 22, SCREEN_W - 40, 2};
        SDL_Rect left = {20, 20, 2, SCREEN_H - 40};
        SDL_Rect right = {SCREEN_W - 22, 20, 2, SCREEN_H - 40};
        SDL_RenderFillRect(renderer, &top);
        SDL_RenderFillRect(renderer, &bottom);
        SDL_RenderFillRect(renderer, &left);
        SDL_RenderFillRect(renderer, &right);
        SDL_SetRenderDrawColor(renderer, accent_r, accent_g, accent_b, 255);
        SDL_Rect line = {112, 326, SCREEN_W - 224, 2};
        SDL_RenderFillRect(renderer, &line);
        draw_text(renderer, NULL, "Hola Mundo", 190, 8, 239, 246, 255);
        draw_text(renderer, NULL, "PULSA BOTON", 354, 3,
                  accent_r, accent_g, accent_b);
        SDL_RenderPresent(renderer);
    } else if (surface) {
        Uint32 background = SDL_MapRGB(surface->format, bg_r, bg_g, bg_b);
        Uint32 border_color = SDL_MapRGB(surface->format, 30, 48, 66);
        SDL_Rect top = {20, 20, SCREEN_W - 40, 2};
        SDL_Rect bottom = {20, SCREEN_H - 22, SCREEN_W - 40, 2};
        SDL_Rect left = {20, 20, 2, SCREEN_H - 40};
        SDL_Rect right = {SCREEN_W - 22, 20, 2, SCREEN_H - 40};
        SDL_Rect line = {112, 326, SCREEN_W - 224, 2};
        SDL_FillRect(surface, NULL, background);
        SDL_FillRect(surface, &top, border_color);
        SDL_FillRect(surface, &bottom, border_color);
        SDL_FillRect(surface, &left, border_color);
        SDL_FillRect(surface, &right, border_color);
        draw_text(NULL, surface, "Hola Mundo", 190, 8, 239, 246, 255);
        SDL_FillRect(surface, &line,
                     SDL_MapRGB(surface->format, accent_r, accent_g, accent_b));
        draw_text(NULL, surface, "PULSA BOTON", 354, 3,
                  accent_r, accent_g, accent_b);
        SDL_UpdateWindowSurface(window);
    }
}

int main(void) {
    SDL_Window *window = NULL;
    SDL_Renderer *renderer = NULL;
    SDL_Surface *surface = NULL;
    SDL_Joystick *joystick = NULL;
    SDL_GameController *controller = NULL;
    int quit = 0;
    Uint32 started;
    SDL_Event event;

    SDL_SetHint(SDL_HINT_RENDER_DRIVER, "software");
    SDL_SetHint(SDL_HINT_RENDER_SCALE_QUALITY, "0");
    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER |
                 SDL_INIT_EVENTS | SDL_INIT_TIMER) != 0) {
        fprintf(stderr, "SDL_Init fallo: %s\n", SDL_GetError());
        return 1;
    }
    window = SDL_CreateWindow("Hola Mundo", SDL_WINDOWPOS_UNDEFINED,
                              SDL_WINDOWPOS_UNDEFINED, SCREEN_W, SCREEN_H,
                              SDL_WINDOW_FULLSCREEN);
    if (!window) {
        fprintf(stderr, "SDL_CreateWindow fallo: %s\n", SDL_GetError());
        SDL_Quit();
        return 2;
    }
    renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    if (!renderer) {
        fprintf(stderr, "Renderer SDL no disponible, intento superficie: %s\n",
                SDL_GetError());
        surface = SDL_GetWindowSurface(window);
    }
    if (!renderer && !surface) {
        fprintf(stderr, "No hay salida grafica SDL: %s\n", SDL_GetError());
        SDL_DestroyWindow(window);
        SDL_Quit();
        return 3;
    }

    SDL_JoystickEventState(SDL_ENABLE);
    SDL_GameControllerEventState(SDL_ENABLE);
    if (SDL_NumJoysticks() > 0) {
        if (SDL_IsGameController(0)) {
            controller = SDL_GameControllerOpen(0);
            if (controller) joystick = SDL_GameControllerGetJoystick(controller);
        } else {
            joystick = SDL_JoystickOpen(0);
        }
        if (!joystick) fprintf(stderr, "Mando no abierto: %s\n", SDL_GetError());
    } else {
        fprintf(stderr, "No se detecto mando SDL; aplica timeout de seguridad.\n");
    }

    draw_frame(renderer, surface, window);
    started = SDL_GetTicks();
    while (!quit && (Uint32)(SDL_GetTicks() - started) < AUTO_EXIT_MS) {
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT || event.type == SDL_KEYDOWN ||
                event.type == SDL_JOYBUTTONDOWN ||
                event.type == SDL_CONTROLLERBUTTONDOWN ||
                (event.type == SDL_WINDOWEVENT &&
                 event.window.event == SDL_WINDOWEVENT_CLOSE)) {
                quit = 1;
            }
        }
        SDL_Delay(10);
    }

    if (controller) SDL_GameControllerClose(controller);
    else if (joystick) SDL_JoystickClose(joystick);
    if (renderer) SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
