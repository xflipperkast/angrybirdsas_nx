#include <switch.h>
#include "selection.h"

/* libandroid.a owns the platform session, input and game lifecycle. */
extern int port_run(int (*select_apk)(const char *, char *, size_t),
                    void (*report_error)(const char *));

static void show_error(const char *message) {
    consoleInit(NULL);
    printf("\n  Angry Birds All Stars\n\n  %s\n\n  sdmc:/switch/angrybirdas_nx\n\n  Press B or + to return.\n", message);
    consoleUpdate(NULL);
    padConfigureInput(1, HidNpadStyleSet_NpadStandard);
    PadState pad;
    padInitializeDefault(&pad);
    while (appletMainLoop()) {
        padUpdate(&pad);
        if (padGetButtonsDown(&pad) & (HidNpadButton_B | HidNpadButton_Plus)) break;
        svcSleepThread(16666667);
    }
    consoleExit(NULL);
}

int main(void) {
    return port_run(find_apk, show_error);
}
