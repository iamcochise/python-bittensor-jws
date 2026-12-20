python.envdir = $(CURDIR)/env
python.version ?= 3.14
python = python$(python.version)
python.pip = $(python.envdir)/bin/pip
ifneq ($(wildcard $(python.envdir)/bin/python),)
python = $(python.envdir)/bin/python
endif
DOCKER_REPO ?= cochise/python-bittensor-jws
VERSION = $(shell cat VERSION)


env:
	@$(python) -m venv $(python.envdir)
	@$(python.pip) install -e '.[develop]'


dist/html:
	@$(python.envdir)/bin/sphinx-build -M dirhtml docs dist/html


docker-push:
	@docker build -t $(DOCKER_REPO):$(VERSION) . && docker push $(DOCKER_REPO):$(VERSION)
	@docker build -t $(DOCKER_REPO):mainline . && docker push $(DOCKER_REPO):mainline
