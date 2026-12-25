API := curso-devops/rest-api-flask
.PHONY: help test compose down
help:
	@echo "make test     Run Flask lint and tests"
	@echo "make compose  Build and run the Flask development stack"
	@echo "make down     Remove the Flask development stack"
test compose down:
	$(MAKE) -C $(API) $@
