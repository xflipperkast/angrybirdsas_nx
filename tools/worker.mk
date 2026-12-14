include $(DEVKITPRO)/libnx/switch_rules
ARCH        := -march=armv8-a+crc+crypto -mtune=cortex-a57 -mtp=soft -fPIE

LDFLAGS     := -specs=$(DEVKITPRO)/libnx/switch.specs -g $(ARCH) -Wl,--wrap=_malloc_r -Wl,--wrap=_free_r -Wl,--wrap=_realloc_r -Wl,--wrap=_calloc_r -Wl,--wrap=_memalign_r -Wl,--wrap=_malloc_usable_size_r -Wl,--wrap=__libnx_exception_entry
LDFLAGS     += -Wl,--wrap=nvc0_vertex_state_create
LDFLAGS     += -Wl,--wrap=diagAbortWithResult -Wl,--wrap=abort
HEAP_ALIAS_SYMBOLS := svcMapMemory svcUnmapMemory svcMapProcessCodeMemory svcUnmapProcessCodeMemory svcCreateTransferMemory
LDFLAGS     += $(foreach symbol,$(HEAP_ALIAS_SYMBOLS),-Wl,--wrap=$(symbol))
LDFLAGS     += -Wl,--wrap=nwindowDequeueBuffer -Wl,--wrap=nwindowQueueBuffer
LDFLAGS     += -Wl,--wrap=nvMapCreate -Wl,--wrap=nvioctlNvhostAsGpu_MapBufferEx
LDFLAGS     += -Wl,--wrap=nwindowConfigureBuffer
LDFLAGS     += -Wl,--wrap=nvioctlChannel_KickoffPb -Wl,--wrap=nvioctlChannel_SubmitGpfifo
LDFLAGS     += -Wl,--wrap=viOpenDisplay -Wl,--wrap=viCloseDisplay
LDFLAGS     += -Wl,--wrap=clock_gettime -Wl,--wrap=clock_getres
LDFLAGS     += -Wl,--wrap=inflate
DNS_SESSION_SYMBOLS := sfdnsresGetAddrInfoRequest sfdnsresGetNameInfoRequest \
                       sfdnsresGetHostByNameRequest sfdnsresGetHostByAddrRequest \
                       sfdnsresGetHostStringErrorRequest sfdnsresGetGaiStringErrorRequest sfdnsresGetCancelHandleRequest
LDFLAGS     += $(foreach symbol,$(DNS_SESSION_SYMBOLS),-Wl,--wrap=$(symbol))
# Include fsdev's internal service submissions, not only APK64's direct FsFile calls.
# Wrap selected libnx filesystem service API entrypoints at the final static link.
FS_TRACE_SYMBOLS := fsFileRead fsFileWrite fsFileFlush fsFileGetSize fsFileSetSize fsFileClose \
                    fsFsOpenFile fsFsCreateFile fsFsDeleteFile fsFsRenameFile \
                    fsFsGetEntryType fsFsGetFileTimeStampRaw \
                    fsFsCreateDirectory fsFsDeleteDirectory fsFsDeleteDirectoryRecursively \
                    fsFsOpenDirectory fsDirRead fsDirClose fsFsCommit \
                    fsFsRenameDirectory fsFsCleanDirectoryRecursively fsFsGetFreeSpace fsFsGetTotalSpace \
                    fsFileOperateRange fsFsQueryEntry
LDFLAGS     += $(foreach symbol,$(FS_TRACE_SYMBOLS),-Wl,--wrap=$(symbol))
LIBS        := -Wl,--start-group -lEGL -lGLESv2 -lglapi -ldrm_nouveau -lvorbisfile -lvorbis -logg `$(PREFIX)pkg-config --libs freetype2` -lcurl -lmbedtls -lmbedx509 -lmbedcrypto -lwebp -lz -lquickjs -Wl,--end-group -lstdc++ -lnx -lm
all:
	$(CC) $(ARCH) -Oz -flto=10 -ffunction-sections -fdata-sections -D__SWITCH__ -I$(LIBNX)/include -I$(WORK) -I$(PORTLIBS)/include -Wall -Wextra -Werror source/main.c source/cursor.c source/arrow.c -Llib -L$(PORTLIBS)/lib -L$(LIBNX)/lib -Wl,--whole-archive -landroid -Wl,--no-whole-archive $(LDFLAGS) -Wl,--gc-sections $(LIBS) -o $(WORK)/worker.elf
	# elf2nro skips the entire asset section without a NACP or icon.
	elf2nro $(WORK)/worker.elf $(WORK)/worker.nro --nacp=$(WORK)/app.nacp --romfsdir=$(WORK)/romfs
