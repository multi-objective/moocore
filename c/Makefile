#-----------------------------------------------------------------------
#  Makefile for moocore
#-----------------------------------------------------------------------
VERSION = 0.20$(REVISION)

S=
## Quiet / verbose output:
ifneq ($(findstring $(MAKEFLAGS),s),s)
  ifdef S
    QUIET_CC   = @echo '   ' CC $@;
    QUIET_CXX  = @echo '   ' CXX $@;
    QUIET_AR   = @echo '   ' AR $@;
    QUIET_LINK = @echo '   ' LINK $@;
    QUIET_RM   = @echo '   ' RM $@;
    ECHO       =
  else
    ECHO       = @echo "$(1)"
  endif
endif

ifeq ($(OS),Windows_NT)
  uname_S:=Windows
else
  uname_S:=$(shell uname -s || echo unknown)
endif
$(info Building on '$(uname_S)')

# ifeq ($(OS),Windows_NT)
#   uname_S:=Windows
#   ECHO = @echo $(1)
#   RM=del /Q
#   MKDIR= @mkdir $(subst /,\,$(1)) > nul 2>&1 || (exit 0)
#   -include Makevars.win
# else
#   uname_S := $(shell gcc -dumpmachine 2>&1)
#   uname_S := $(subst MINGW,mingw,$(uname_S))
#   ifneq (,$(findstring mingw,$(uname_S)))
#     MKDIR= @mkdir $(subst /,\,$(1)) > nul 2>&1 || (exit 0)
#     RM=del /Q
#     uname_S:=mingw
#     ECHO = @echo $(1)
#   else
#     ## Detect system and machine type:
#     uname_S :=$(shell uname -s || echo unknown)
#     uname_M :=$(shell uname -m || echo unknown)
#     ECHO = @echo "$(1)"
#    include Makevars
#   endif
# endif
MKDIR= @mkdir -p $(1)

DEBUG?=0
BINDIR?=../bin
BINDIR:=$(abspath $(BINDIR))

## Define source files
SRCS =  avl.c                                                                \
        cmdline.c                                                            \
        dominatedsets.c                                                      \
        eaf3d.c                                                              \
        eaf.c                                                                \
        eafdiff.c                                                            \
        eaf_main.c                                                           \
        epsilon.c                                                            \
        r2_exact.c                                                           \
        hv3dplus.c                                                           \
        hv4d.c                                                               \
        hv.c                                                                 \
        hvapprox.c                                                           \
        hvc3d.c                                                              \
        hv_contrib.c                                                         \
        igd.c                                                                \
        io.c                                                                 \
        libutil.c                                                            \
        main-archiver.o                                                      \
        main-hv.c                                                            \
        main-hvapprox.c                                                      \
	main-nondominated.c                                                  \
        mt19937/mt19937.c                                                    \
        ndsort.c                                                             \
        nondominated.c                                                       \
        pareto.c                                                             \
        rng.c                                                                \
        timer.c                                                              \
	treap2d_fixed_size.c                                                 \
	treap_archive.c                                                      \
        whv.c                                                                \
        whv_hype.c

HDRS =  avl.h                                                                \
        bit_array.h                                                          \
        cmdline.h                                                            \
        common.h                                                             \
        config.h                                                             \
        cvector.h                                                            \
        eaf.h                                                                \
        epsilon.h                                                            \
        r2_exact.h                                                           \
        gcc_attribs.h                                                        \
        hv.h                                                                 \
        hvapprox.h                                                           \
        hv_priv.h                                                            \
        hv3d_priv.h                                                          \
        hv4d_priv.h                                                          \
        hvc4d_priv.h                                                         \
        igd.h                                                                \
        io.h                                                                 \
        io_priv.h                                                            \
        libmoocore-config.h	                                             \
        mt19937/mt19937.h                                                    \
        nondominated.h                                                       \
        nondominated_kung.h                                                  \
	pow_int.h                                                            \
        rng.h                                                                \
        sort.h                                                               \
        timer.h                                                              \
	treap2d.h                                                            \
	treap2d_dlnode.h                                                     \
	treap2d_fixed_size.h                                                 \
        whv.h                                                                \
        whv_hype.h                                                           \
        ziggurat_constants.h

# Relative to root folder.
DIST_OTHER_FILES =  git_version *.mk
DIST_ROOT_FILES = Makefile README.md LICENSE
OBJS  = $(SRCS:.c=.o)
OBJS := $(OBJS:.cpp=.o)

LDLIBS=-lm
EXE_LDFLAGS=$(LDLIBS)

include gitversion.mk

ifneq ($(uname_S),Cygwin)
CPPFLAGS += -D_GNU_SOURCE
else
CPPFLAGS += -U_GNU_SOURCE
endif

SHLIB_CFLAGS = -fvisibility=hidden -DMOOCORE_SHARED_LIB $(OPT_CFLAGS) $(MARCH_FLAGS)
SHLIB_LDFLAGS = -shared

# Platform-specific linker flags
ifeq ($(uname_S),Linux)
  SHLIB_CFLAGS += -fPIC
  SHLIB_LDFLAGS += $(LDLIBS) -Wl,--no-undefined
  SHLIB_EXT=so
endif
ifeq ($(uname_S),Darwin)
  SHLIB_CFLAGS += -fPIC
  SHLIB_LDFLAGS += $(LDLIBS)
  SHLIB_EXT=dylib
endif
ifeq ($(uname_S),Windows)
  # No LTO for Windows.
  OPT_CFLAGS = -DNDEBUG -O2
  MARCH_FLAGS=
  SHLIB_EXT=dll
endif

EXE_CFLAGS += $(SANITIZERS) $(OPT_CFLAGS) $(MARCH_FLAGS) $(WARN_CFLAGS) \
	-DDEBUG=$(DEBUG) -DVERSION='"$(VERSION)"' -DMARCH='"$(gcc-guess-march)"'


# List of test target base names
TEST_NAMES := archiver eaf nondominated hv hvapprox igd epsilon dominatedsets ndsort
ASAN_TARGETS := $(addprefix asan-,$(TEST_NAMES))
UBSAN_TARGETS:= $(addprefix ubsan-,$(TEST_NAMES))
TEST_TARGETS := $(addprefix test-,$(TEST_NAMES))
TIME_TARGETS := $(addprefix time-,$(TEST_NAMES))
ALL_NAMES := $(TEST_NAMES)

EXE_FILES := $(addsuffix $(EXE), $(addprefix $(BINDIR)/,$(ALL_NAMES)))

SHLIB=libmoocore.$(SHLIB_EXT)
CXXSHLIB=libmoocorepp.$(SHLIB_EXT)

.PHONY : default doc all clean-obj clean dist $(ALL_NAMES) test time shlibs unittest

default: $(EXE_FILES)

all: clean
	$(MAKE) default

doc: all
	python3 update_readme.py

%.o : %.cpp
	$(QUIET_CXX)$(CXX) $(CPPFLAGS) $(EXE_CFLAGS) $(CFLAGS) -c -o $@ $<

%.o : %.c
	$(QUIET_CC)$(CC) $(CPPFLAGS) $(EXE_CFLAGS) $(CFLAGS) -c -o $@ $<

$(ALL_NAMES): %: $(BINDIR)/%$(EXE)

include libhv.mk

$(BINDIR)/archiver$(EXE): main-archiver.o io.o treap_archive.o nondominated.o treap2d_fixed_size.o
$(BINDIR)/dominatedsets$(EXE): dominatedsets.o nondominated.o treap2d_fixed_size.o
$(BINDIR)/eaf$(EXE): eaf.o eaf_main.o eaf3d.o avl.o
$(BINDIR)/epsilon$(EXE): epsilon.o nondominated.o treap2d_fixed_size.o
$(BINDIR)/hv$(EXE): main-hv.o timer.o $(LIBHV_OBJS)
$(BINDIR)/hvapprox$(EXE): main-hvapprox.o timer.o hvapprox.o rng.o mt19937/mt19937.o nondominated.o treap2d_fixed_size.o
$(BINDIR)/igd$(EXE): igd.o nondominated.o treap2d_fixed_size.o
$(BINDIR)/ndsort$(EXE): ndsort.o pareto.o $(LIBHV_OBJS)
$(BINDIR)/nondominated$(EXE): main-nondominated.o timer.o nondominated.o treap2d_fixed_size.o

$(EXE_FILES): cmdline.o io.o
	$(call MKDIR, $(BINDIR)/)
	$(call ECHO,--> Building $@ version $(VERSION) <---)
	$(QUIET_LINK)$(CC) -o $@ $^ $(EXE_CFLAGS) $(CFLAGS) $(EXE_LDFLAGS) $(LDFLAGS)

avl.o: avl.h
cmdline.o: cmdline.h io.h
dominatedsets.o: cmdline.h io.h nondominated.h epsilon.h
eaf.o: eaf.h io.h bit_array.h cvector.h
eaf3d.o: eaf.h io.h bit_array.h cvector.h avl.h
eaf_main.o: cmdline.h io.h eaf.h bit_array.h cvector.h
epsilon.o: cmdline.h io.h nondominated.h epsilon.h
hv.o: hv.h hv_priv.h hvc4d_priv.h sort.h libmoocore-config.h
hv3dplus.o: hv_priv.h sort.h hv3d_priv.h treap2d.h
hv4d.o: hv4d_priv.h hv_priv.h sort.h
hv_contrib.o: hv.h libmoocore-config.h nondominated.h
hvapprox.o: hvapprox.h pow_int.h rng.h mt19937/mt19937.h
hvc3d.o: hv_priv.h sort.h hv3d_priv.h treap2d.h
igd.o: cmdline.h io.h nondominated.h igd.h pow_int.h
io.o: io.h io_priv.h
main-archiver.o: cmdline.h io.h treap_archive.h treap2d.h nd_tree.h libmoocore-config.h
main-hv.o: cmdline.h io.h hv.h timer.h libmoocore-config.h nondominated.h hvapprox.h
main-hvapprox.o: cmdline.h io.h hvapprox.h
main-nondominated.o : cmdline.h io.h nondominated.h nondominated_kung.h
ndsort.o: cmdline.h io.h nondominated.h hv.h
nondominated.h: nondominated_kung.h
nondominated.o: nondominated.h nondominated_kung.h treap2d_fixed_size.h
pareto.o: nondominated.h treap2d_fixed_size.h
rng.o: rng.h mt19937/mt19937.h ziggurat_constants.h
timer.o: timer.h
treap2d_fixed_size.o: treap2d_fixed_size.h
treap2d_fixed_size.h: treap2d.h
$(OBJS): common.h gcc_attribs.h config.h maxminclamp.h

# Unit tests of the allocation wrappers in common.h.
UNITTEST_EXE := $(BINDIR)/test_alloc$(EXE)
test_alloc.o: common.h gcc_attribs.h config.h maxminclamp.h
$(UNITTEST_EXE): test_alloc.o
	$(call MKDIR, $(BINDIR)/)
	$(QUIET_LINK)$(CC) -o $@ $^ $(EXE_CFLAGS) $(CFLAGS) $(EXE_LDFLAGS) $(LDFLAGS)

unittest: $(UNITTEST_EXE)
	$(UNITTEST_EXE)
	@for fn in malloc calloc realloc; do                                     \
		if $(UNITTEST_EXE) $$fn 2>&1 | grep -q 'overflows size_t'; then       \
			echo "test_alloc: $$fn overflow detected";                          \
		else                                                                  \
			echo "test_alloc: $$fn overflow NOT detected"; exit 1;              \
		fi;                                                                   \
	done

shlibs: clean $(SHLIB) $(CXXSHLIB)

$(SHLIB): CFLAGS += $(SHLIB_CFLAGS)
$(SHLIB): $(LIBHV_OBJS)
	$(QUIET_CC)$(CC) $(CFLAGS) $(CPPFLAGS) $(LDFLAGS) -o $@ $^ $(SHLIB_LDFLAGS)

$(CXXSHLIB): CFLAGS += $(SHLIB_CFLAGS)
$(CXXSHLIB): $(LIBHV_OBJS)
	$(QUIET_CXX)$(CXX) $(CFLAGS) $(CPPFLAGS) $(LDFLAGS) -o $@ $^ $(SHLIB_LDFLAGS)

clean-obj:
	$(call ECHO,---> Removing object files: $(OBJS) <---)
	@$(RM) $(OBJS) $(HV_OBJS) $(HV_LIB) test_alloc.o

clean: clean-obj
	@-$(RM) *.s *.i *.gcda mt19937/*.gcda
	@-$(RM) config.status config.log
	@-$(RM) $(SHLIB) $(CXXSHLIB) $(UNITTEST_EXE)
	@for exe in $(EXE_FILES); do \
		echo "---> Removing $$exe <---"; \
		$(RM) $$exe; \
	done

TESTSUITE:="../testsuite"
asan: OPT_CFLAGS ?=-O3 -g3
asan: SANITIZERS ?=$(DEFAULT_ASAN_FLAGS)
asan:
	@if ! test -d $(TESTSUITE); then  		    	         \
	    echo "Error: Testsuite not found in $(TESTSUITE)" && exit 1; \
	fi
	$(MAKE) all DEBUG=$(DEBUG) SANITIZERS="$(SANITIZERS)" OPT_CFLAGS="$(OPT_CFLAGS)"
	$(MAKE) $(ASAN_TARGETS)

$(ASAN_TARGETS): target=$(subst asan-,,$@)
$(ASAN_TARGETS): OPT_CFLAGS ?=-O3 -g3
$(ASAN_TARGETS): SANITIZERS ?=$(DEFAULT_ASAN_FLAGS)
$(ASAN_TARGETS):
	$(MAKE) $(target) DEBUG=$(DEBUG) SANITIZERS="$(SANITIZERS)" OPT_CFLAGS="$(OPT_CFLAGS)"
	$(call ECHO,---> Testing $(target) for errors (DEBUG=$(DEBUG), $(SANITIZERS)) <--- )

	cd $(TESTSUITE)/$(target) && \
	export ASAN_OPTIONS='$(ASAN_OPTIONS)' && \
	../regtest.py $(BINDIR)/$(target)$(EXE) && cd $(PWD)

ubsan: OPT_CFLAGS ?=-O2 -g3
ubsan: SANITIZERS ?=$(DEFAULT_UBSAN_FLAGS)
ubsan:
	@if ! test -d $(TESTSUITE); then  		    	         \
	    echo "Error: Testsuite not found in $(TESTSUITE)" && exit 1; \
	fi
	$(MAKE) all DEBUG=$(DEBUG) SANITIZERS="$(SANITIZERS)" OPT_CFLAGS="$(OPT_CFLAGS)"
	$(MAKE) $(UBSAN_TARGETS)

$(UBSAN_TARGETS): target=$(subst ubsan-,,$@)
$(UBSAN_TARGETS): OPT_CFLAGS ?=-O2 -g3
$(UBSAN_TARGETS): SANITIZERS ?=$(DEFAULT_UBSAN_FLAGS)
$(UBSAN_TARGETS):
	$(MAKE) $(target) DEBUG=$(DEBUG) SANITIZERS="$(SANITIZERS)" OPT_CFLAGS="$(OPT_CFLAGS)"
	$(call ECHO,---> Testing $(target) for errors (DEBUG=$(DEBUG), $(SANITIZERS)) <--- )

	cd $(TESTSUITE)/$(target) && \
	export UBSAN_OPTIONS='$(UBSAN_OPTIONS)' && \
	../regtest.py $(BINDIR)/$(target)$(EXE) && cd $(PWD)

test: OPT_CFLAGS ?=-Og -g3
test: SANITIZERS ?=
test:
	@if ! test -d $(TESTSUITE); then  		    	         \
	    echo "Error: Testsuite not found in $(TESTSUITE)" && exit 1; \
	fi
	$(MAKE) all DEBUG=1 SANITIZERS="$(SANITIZERS)" OPT_CFLAGS="$(OPT_CFLAGS)"
	$(MAKE) $(TEST_TARGETS)

$(TEST_TARGETS): target=$(subst test-,,$@)
$(TEST_TARGETS): OPT_CFLAGS ?=-Og -g3
$(TEST_TARGETS): SANITIZERS ?=
$(TEST_TARGETS):
	$(MAKE) $(target) DEBUG=1 SANITIZERS="$(SANITIZERS)" OPT_CFLAGS="$(OPT_CFLAGS)"
	$(call ECHO,---> Testing $(target) for errors (DEBUG=1) <--- )
	@cd $(TESTSUITE)/$(target) && ../regtest.py $(BINDIR)/$(target)$(EXE) && cd $(PWD)

time:
	@if ! test -d $(TESTSUITE); then  		    	         \
	    echo "Error: Testsuite not found in $(TESTSUITE)" && exit 1; \
	fi
	$(MAKE) all DEBUG=0 SANITIZERS=""
	$(MAKE) $(TIME_TARGETS)

$(TIME_TARGETS): target=$(subst time-,,$@)
$(TIME_TARGETS):
	$(MAKE) $(target) DEBUG=0 SANITIZERS=""
	$(call ECHO,---> Testing $(target) for speed (DEBUG=0) <--- )
	@cd $(TESTSUITE)/$(target) && ../regtest.py $(BINDIR)/$(target)$(EXE) && cd $(PWD)

DIST_SRC_FILES = $(DIST_OTHER_FILES) $(SRCS) $(HDRS)
DIST_SRC:= moocore-$(VERSION)-src
dist: DEBUG=0
dist: CDEBUG=
dist: all
	$(call MKDIR,../$(DIST_SRC)
	@(rsync -rlpC --exclude=.svn $(DIST_SRC_FILES) ../$(DIST_SRC)/ \
	&& cd .. \
	&& tar cf - $(DIST_SRC) | gzip -f9 > $(DIST_SRC).tar.gz \
	&& rm -rf ./$(DIST_SRC)/* && rmdir ./$(DIST_SRC)/ \
	&& echo "$(DIST_SRC).tar.gz created." && cd $(PWD) )

TAGS: *.c *.h
	etags *.c *.h

include gcc.mk
