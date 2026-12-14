#pragma once
#include <dirent.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>
#include <sys/stat.h>

static int find_apk(const char *root, char *path, size_t cap) {
    DIR *dir = opendir(root);
    if (!dir) return errno;
    int result = ENOENT;
    for (;;) {
        errno = 0;
        struct dirent *entry = readdir(dir);
        if (!entry) {
            if (errno) result = errno;
            break;
        }
        const char *name = entry->d_name;
        const char *ext = strrchr(name, '.');
        if (name[0] == '.' || !ext || strcasecmp(ext, ".apk")) continue;
        char candidate[1024];
        int n = snprintf(candidate, sizeof candidate, "%s/%s", root, name);
        if (n < 0 || (size_t)n >= sizeof candidate || (size_t)n >= cap) {
            result = ENAMETOOLONG;
            break;
        }
        struct stat st;
        if (stat(candidate, &st)) {
            result = errno;
            break;
        }
        if (!S_ISREG(st.st_mode)) continue;
        if (result == 0) {
            result = EEXIST;
            break;
        }
        memcpy(path, candidate, (size_t)n + 1);
        result = 0;
    }
    closedir(dir);
    return result;
}
