#include <assert.h>
#include <stdio.h>
#include <unistd.h>
#include "../source/selection.h"

int main(void) {
    char path[256];
    assert(find_apk("missing", path, sizeof path) == ENOENT);
    assert(mkdir("fake.apk", 0700) == 0);
    assert(fclose(fopen("a.apk.bak", "w")) == 0);
    assert(find_apk(".", path, sizeof path) == ENOENT);
    assert(fclose(fopen("All Stars 1.2.8.1.APK", "w")) == 0);
    assert(find_apk(".", path, 4) == ENAMETOOLONG);
    assert(find_apk(".", path, sizeof path) == 0);
    assert(strcmp(path, "./All Stars 1.2.8.1.APK") == 0);
    assert(fclose(fopen("other.apk", "w")) == 0);
    assert(find_apk(".", path, sizeof path) == EEXIST);
    assert(unlink("other.apk") == 0);
    assert(find_apk(".", path, sizeof path) == 0);
}
