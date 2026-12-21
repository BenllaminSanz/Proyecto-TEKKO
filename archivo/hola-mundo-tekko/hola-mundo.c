/* PoC gráfica SDL2 para la TEKKO ONE (userspace Linux armhf/A33). */
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned char *glyph(char c)
{
    static const unsigned char H[7] = {17,17,17,31,17,17,17};
    static const unsigned char o[7] = {0,0,14,17,17,17,14};
    static const unsigned char l[7] = {12,4,4,4,4,4,14};
    static const unsigned char a[7] = {0,0,14,1,15,17,15};
    static const unsigned char M[7] = {17,27,21,21,17,17,17};
    static const unsigned char u[7] = {0,0,17,17,17,19,13};
    static const unsigned char n[7] = {0,0,22,25,17,17,17};
    static const unsigned char d[7] = {1,1,13,19,17,19,13};

    switch (c) {
    case 'H': return H;
    case 'o': return o;
    case 'l': return l;
    case 'a': return a;
    case 'M': return M;
    case 'u': return u;
    case 'n': return n;
    case 'd': return d;
    default: return NULL;
    }
}

static void draw_message(SDL_Renderer *renderer, int width, int height)
{
    const char *text = "Hola Mundo";
    const int length = (int)strlen(text);
    int scale = width / (length * 6);
    int vertical_scale = height / 9;
    if (scale > vertical_scale) scale = vertical_scale;
    if (scale < 1) scale = 1;

    const int text_width = (length * 6 - 1) * scale;
    const int text_height = 7 * scale;
    const int origin_x = (width - text_width) / 2;
    const int origin_y = (height - text_height) / 2;

    SDL_SetRenderDrawColor(renderer, 255, 255, 255, 255);
    SDL_RenderClear(renderer);
    SDL_SetRenderDrawColor(renderer, 18, 20, 17, 255);

    for (int i = 0; i < length; ++i) {
        const unsigned char *rows = glyph(text[i]);
        if (!rows) continue;
        for (int y = 0; y < 7; ++y) {
            for (int x = 0; x < 5; ++x) {
                if (rows[y] & (1u << (4 - x))) {
                    SDL_Rect pixel = {
                        origin_x + (i * 6 + x) * scale,
                        origin_y + y * scale,
                        scale,
                        scale
                    };
                    SDL_RenderFillRect(renderer, &pixel);
                }
            }
        }
    }
    SDL_RenderPresent(renderer);
}

static void log_input_devices(void)
{
    const int count = SDL_NumJoysticks();
    fprintf(stderr, "SDL joystick_count=%d\n", count);
    for (int i = 0; i < count; ++i) {
        fprintf(stderr, "SDL joystick[%d]=%s game_controller=%s\n", i,
                SDL_JoystickNameForIndex(i) ? SDL_JoystickNameForIndex(i) : "(sin nombre)",
                SDL_IsGameController(i) ? "yes" : "no");
    }
}

int main(void)
{
    SDL_version version;
    SDL_GetVersion(&version);
    fprintf(stderr, "hola-mundo: start SDL=%u.%u.%u\n",
            version.major, version.minor, version.patch);
    fprintf(stderr, "environment SDL_VIDEODRIVER=%s SDL_RENDER_DRIVER=%s\n",
            getenv("SDL_VIDEODRIVER") ? getenv("SDL_VIDEODRIVER") : "(unset)",
            getenv("SDL_RENDER_DRIVER") ? getenv("SDL_RENDER_DRIVER") : "(unset)");

    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER | SDL_INIT_EVENTS) != 0) {
        fprintf(stderr, "ERROR SDL_Init: %s\n", SDL_GetError());
        return 10;
    }
    SDL_JoystickEventState(SDL_ENABLE);
    SDL_GameControllerEventState(SDL_ENABLE);
    fprintf(stderr, "SDL video_driver=%s\n",
            SDL_GetCurrentVideoDriver() ? SDL_GetCurrentVideoDriver() : "(none)");
    log_input_devices();

    SDL_GameController *controller = NULL;
    SDL_Joystick *joystick = NULL;
    for (int i = 0; i < SDL_NumJoysticks(); ++i) {
        if (SDL_IsGameController(i)) {
            controller = SDL_GameControllerOpen(i);
            if (controller) {
                fprintf(stderr, "opened game_controller=%s\n", SDL_GameControllerName(controller));
                break;
            }
            fprintf(stderr, "WARN SDL_GameControllerOpen[%d]: %s\n", i, SDL_GetError());
        }
    }
    if (!controller && SDL_NumJoysticks() > 0) {
        joystick = SDL_JoystickOpen(0);
        if (joystick)
            fprintf(stderr, "opened joystick=%s\n", SDL_JoystickName(joystick));
        else
            fprintf(stderr, "WARN SDL_JoystickOpen: %s\n", SDL_GetError());
    }

    SDL_Window *window = SDL_CreateWindow("Hola Mundo - Tekko",
            SDL_WINDOWPOS_UNDEFINED, SDL_WINDOWPOS_UNDEFINED,
            640, 480, SDL_WINDOW_FULLSCREEN_DESKTOP);
    if (!window) {
        fprintf(stderr, "ERROR SDL_CreateWindow: %s\n", SDL_GetError());
        if (controller) SDL_GameControllerClose(controller);
        if (joystick) SDL_JoystickClose(joystick);
        SDL_Quit();
        return 11;
    }

    SDL_Renderer *renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    if (!renderer) {
        fprintf(stderr, "ERROR SDL_CreateRenderer(software): %s\n", SDL_GetError());
        SDL_DestroyWindow(window);
        if (controller) SDL_GameControllerClose(controller);
        if (joystick) SDL_JoystickClose(joystick);
        SDL_Quit();
        return 12;
    }
    int width = 0, height = 0;
    SDL_GetRendererOutputSize(renderer, &width, &height);
    fprintf(stderr, "window fullscreen size=%dx%d renderer=software\n", width, height);
    draw_message(renderer, width, height);

    /* Discard the menu-selection button if it is still held during launch. */
    SDL_Delay(300);
    SDL_FlushEvents(SDL_FIRSTEVENT, SDL_LASTEVENT);
    fprintf(stderr, "ready: press any physical controller button to exit\n");

    int done = 0;
    SDL_Event event;
    while (!done) {
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT || event.type == SDL_KEYDOWN) {
                done = 1;
                break;
            }
            if (event.type == SDL_CONTROLLERBUTTONDOWN || event.type == SDL_JOYBUTTONDOWN) {
                fprintf(stderr, "exit requested by controller button\n");
                done = 1;
                break;
            }
        }
        if (!done) SDL_Delay(10);
    }

    fprintf(stderr, "hola-mundo: normal exit\n");
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    if (controller) SDL_GameControllerClose(controller);
    if (joystick) SDL_JoystickClose(joystick);
    SDL_Quit();
    return 0;
}
