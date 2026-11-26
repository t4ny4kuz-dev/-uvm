PYTHON ?= python3

.PHONY: test clean

test:
	$(PYTHON) -m unittest discover -s tests -v

clean:
	rm -rf build src/__pycache__ tests/__pycache__
