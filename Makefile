PYTHON ?= python3
BUILD = build

.PHONY: test demo clean

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	mkdir -p $(BUILD)
	$(PYTHON) src/asm.py examples/04_task_vector_ge_235.json $(BUILD)/task.bin --test
	$(PYTHON) src/vm.py $(BUILD)/task.bin $(BUILD)/task.csv --range 0 24
	cat $(BUILD)/task.csv

clean:
	rm -rf $(BUILD) src/__pycache__ tests/__pycache__
