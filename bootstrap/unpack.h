#pragma once
#include <lzma.h>

/* Stream only into a temporary file. The caller checks its hash before rename. */
static bool unpack_runtime(FILE *input, FILE *output, uint64_t expected) {
    unsigned char in[32768], out[32768];
    lzma_stream stream = LZMA_STREAM_INIT;
    if (lzma_stream_decoder(&stream, 48ULL << 20, 0) != LZMA_OK) return false;
    bool ok = false;
    for (;;) {
        if (!stream.avail_in) {
            stream.avail_in = fread(in, 1, sizeof in, input);
            stream.next_in = in;
            if (ferror(input)) break;
        }
        stream.next_out = out;
        stream.avail_out = sizeof out;
        lzma_ret result = lzma_code(&stream, feof(input) ? LZMA_FINISH : LZMA_RUN);
        size_t count = sizeof out - stream.avail_out;
        if (stream.total_out > expected || fwrite(out, 1, count, output) != count) break;
        if (result == LZMA_STREAM_END) {
            ok = stream.total_out == expected && !stream.avail_in &&
                 fgetc(input) == EOF && !ferror(input);
            break;
        }
        if (result != LZMA_OK) break;
    }
    lzma_end(&stream);
    return ok;
}
