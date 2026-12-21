# Testes no host da biblioteca de protocolo ORLA-AP
CC      ?= gcc
CFLAGS  ?= -std=c99 -Wall -Wextra -Wpedantic -Wconversion -Werror -O2 -fsanitize=address,undefined -g
INC     = -Ilib/orla_proto
SRC     = lib/orla_proto/orla_proto.c lib/orla_proto/orla_queue.c

.PHONY: test clean
test: build/test_proto
	./build/test_proto

build/test_proto: $(SRC) tests/test_proto.c lib/orla_proto/*.h
	mkdir -p build
	$(CC) $(CFLAGS) $(INC) $(SRC) tests/test_proto.c -o $@

clean:
	rm -rf build

# Nó ORLA para PC (prova de conceito software-in-the-loop: sim/poc_two_devices.py)
APP_SRC = app/orla_node.c app/host_main.c
build/orla_node_host: $(SRC) $(APP_SRC) app/*.h lib/orla_proto/*.h
	mkdir -p build
	$(CC) -std=c99 -Wall -Wextra -Werror -O2 -DORLA_QUEUE_CAP=512 $(INC) -Iapp $(SRC) $(APP_SRC) -lm -o $@

.PHONY: node
node: build/orla_node_host
