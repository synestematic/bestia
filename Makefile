PKG=bestia
PYENV=pypi
DISTR_DIRS = dist build ${PKG}.egg-info

default: build install clean

.PHONY: test
test:
	@python3 -m unittest discover -s tests -v

upload: build install publish clean

get_version: setup.py
	@$(eval VERSION := $(shell cat setup.py | grep version | cut -d'=' -f 2 | cut -d',' -f 1))

# setup env to build/upload package
pypi:
	pyenv activate $(PYENV)
	python -m pip -r requirements-pypi.txt

build: get_version setup.py ${PKG}
	@echo "Building ${PKG} ${VERSION}..."
	@PYENV_VERSION="$(PYENV)" pyenv exec python setup.py sdist bdist_wheel

install: get_version ${DISTR_DIRS}
	@echo "Installing ${PKG} ${VERSION}"
	@PYENV_VERSION="$(PYENV)" pyenv exec python -m pip install --ignore-installed "dist/$(PKG)-$(VERSION)-py3-none-any.whl"

publish: dist
	@echo "Uploading to PyPI "
	@twine upload dist/*

clean:
	@echo "Cleaning up"
	@for dir in ${DISTR_DIRS} ; do \
		[ -d "$${dir}" ] && rm -rf "$${dir}" && echo "Deleted $${dir} directory" \ ; \
	done
