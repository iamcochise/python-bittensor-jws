python.envdir = $(CURDIR)/env
python.version ?= 3.14
python = python$(python.version)
python.pip = $(python.envdir)/bin/pip
ifneq ($(wildcard $(python.envdir)/bin/python),)
python = $(python.envdir)/bin/python
endif


env:
	@$(python) -m venv $(python.envdir)
	@$(python.pip) install -e '.[develop]'


dist/html:
	@$(python.envdir)/bin/sphinx-build -M dirhtml docs dist/html
