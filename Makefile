# make                               build phoned and every app
# make send-host PS5=<console ip>    send phoned to the console's ELF loader (port 9021)
# make send APP=<app> PS5=<ip>       send one app (apps/<app>)
# make release                       release/: FruitBasket.elf (phoned, with the FruitBasket app) + install-<app>.elf for the other apps
# make repo REPO=<dir>               add every app to a FruitBasket repo (a folder to publish)
APPS := $(notdir $(patsubst %/,%,$(dir $(wildcard apps/*/Makefile))))
PS5 ?=
APP ?=

all: host $(APPS)

host:
	$(MAKE) -C sdk

$(APPS):
	$(MAKE) -C apps/$@

send-host:
	$(MAKE) -C sdk send PS5=$(PS5)

send:
	@test -n "$(APP)" || { echo "set APP=<app>: $(APPS)"; exit 1; }
	$(MAKE) -C apps/$(APP) send PS5=$(PS5)

# the credits' brand logos are git-ignored (icons/): without them a build leaves those logos out, so a release needs them
LOGOS = instagram youtube kofi
logos:
	@for k in $(LOGOS); do test -f icons/$$k.png || { echo "icons/$$k.png missing (git-ignored brand logo): copy icons/ in first"; exit 1; }; done

release: logos all
	mkdir -p release && cp sdk/build/phoned.elf release/FruitBasket.elf
	for a in $(filter-out fruitbasket $(NOT_SERVED),$(APPS)); do $(MAKE) -C apps/$$a release && cp apps/$$a/build/install-*.elf release/; done   # (FruitBasket: in phoned)

# FruityFish (GPL, github.com/hadobedo/FruityFish), checked out next to this repo: its phone app (FruityFish/phone,
# built against this checkout) and its radio payload (make -C ../FruityFish)
FF_PHONE = $(wildcard ../FruityFish/phone)
RADIO = $(if $(wildcard ../FruityFish/fruitymusic.elf),--mirrors repo/fruitymusic.json)   # (slug fruityfish_radio kept: 0.1 installs update in place)
# apps not served yet (built, not in the repo): mvfg_main, ps5-mvfg for Sword_PDF's main builds - waits for a main release with
# the code-caves fix (main builds crash next to FruitBasket without it). To serve it: drop it here, and point
# repo/mvfg_main.json at that release (MVFG_MAIN = --mirrors repo/mvfg_main.json)
NOT_SERVED := mvfg_main   # not in the repo or the release
MVFG_MAIN =
repo: logos $(APPS)
	@test -n "$(REPO)" || { echo "set REPO=<repo dir>"; exit 1; }
	$(if $(FF_PHONE),$(MAKE) -B -C $(FF_PHONE) FRUITBASKET=$(CURDIR))   # (-B: a build there against its own SDK copy is not reused)
	$(MAKE) -C sdk   # phoned: the package "phoned" (repo/phoned.json)
	python3 sdk/tools/repo.py $(REPO) --mirrors repo/phoned.json --mirrors repo/mirrors.json $(RADIO) $(MVFG_MAIN) $(if $(wildcard repo/local.json),--mirrors repo/local.json) $(addprefix apps/,$(filter-out $(NOT_SERVED),$(APPS))) $(FF_PHONE)

clean:
	$(MAKE) -C sdk clean
	for a in $(APPS); do $(MAKE) -C apps/$$a clean; done
	rm -rf release

.PHONY: all host $(APPS) send-host send release repo clean logos
