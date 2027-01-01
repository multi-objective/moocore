# This file should be almost identical to
# https://github.com/multi-objective/mooplot/blob/main/python/Makefile

PYTHON := $(if $(VIRTUAL_ENV),$(VIRTUAL_ENV)/bin/python3,python3)
PIP := $(PYTHON) -m pip

.PHONY : install dev-install build test doc fastdoc clean cleandoc docdeps pre-commit benchmarks codspeed

install: build
	$(PIP) install . --disable-pip-version-check

dev-install: build
	$(PIP) install -e . --disable-pip-version-check

build:
	$(PYTHON) -m build

test:
	tox

pre-commit:
	pre-commit autoupdate
	pre-commit run -a

docdeps:
	$(PIP) install .[docs] --disable-pip-version-check --quiet

show:
	$(MAKE) -C doc show

doc:
	$(MAKE) -C doc html

fastdoc:
	$(MAKE) -C doc html-noplot

cleandoc:
	$(MAKE) -C doc clean

typecheck:
	tox -e type

clean:
	$(MAKE) cleandoc
	$(MAKE) -C src/moocore/libmoocore/ clean
	find . -name '__pycache__' | xargs $(RM) -r
	$(RM) -r .pytest_cache .tox .ruff_cache build src/*.egg-info/ doc/source/auto_examples
	$(RM) .coverage coverage.xml c_coverage.xml dist/* src/moocore/*.so

codspeed:
	@echo "Requires: pip install .[codspeed]"
	$(PYTHON) -m pytest benchmarks/codspeed --codspeed -p no:cacheprovider --codspeed-warmup-time .5 --codspeed-max-time 1

py-benchmark:
	$(PYTHON) -m pytest benchmarks/codspeed/ --benchmark-only --benchmark-columns=min,stddev,rounds,iterations --benchmark-sort=fullname --benchmark-group-by=name --benchmark-autosave

py-benchmark-compare:
	 cd .benchmarks && pytest-benchmark compare */* --group-by name --columns min,mean,stddev,rounds,iterations --sort fullname

benchmarks: install
	$(RM) ./benchmarks/*_bench-*.png
	cd benchmarks                             && \
	$(PYTHON) -m bench_epsilon                && \
	$(PYTHON) -m bench_hv                     && \
	$(PYTHON) -m bench_hvapprox               && \
	$(PYTHON) -m bench_igdplus                && \
	$(PYTHON) -m bench_ndom                   && \
	$(PYTHON) -m bench_ndsort                 && \
	mv *.png -t ../doc/source/_static/bench/  && \
	cd ..
	$(MAKE) -C doc html
	$(MAKE) -C doc show
