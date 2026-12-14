all:
	bash build.sh
check:
	bash tests/run.sh
.PHONY: all check
