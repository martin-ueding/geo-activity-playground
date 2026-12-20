# Set up a development environment

In this how-to you will find the necessary steps to set up a development environment to run the latest development version and contribute code and documentation changes.

The following assumptions are made:

- You have some basic knowledge about the Git version control system.
- You have a programmer's code editor or IDE like [VS Code](https://code.visualstudio.com/) or [PyCharm](https://www.jetbrains.com/pycharm/download/?section=linux) installed.

If you want to contribute changes, you will also need these:

- You know some Python (for contributing code) or Markdown (for contributing documentation).
- You have a [GitHub](https://github.com/) account and have authentication via SSH set up or will use HTTPS.
- You know how to create a fork and a pull request.

## Obtain the Git repository

First you need to obtain the Git repository from GitHub. If you have a GitHub account and have set up your SSH key, then use SSH to clone:

```bash
git clone git@github.com:martin-ueding/geo-activity-playground.git
```

Otherwise use HTTPS:

```bash
git clone https://github.com/martin-ueding/geo-activity-playground.git
cd geo-activity-playground
```

Either way you will now have a new directory `geo-activity-playground` which contains the code.

## Set up uv

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

Follow the [official installation guide](https://docs.astral.sh/uv/getting-started/installation/) to install `uv`.

Then you can create the development environment by letting `uv` download and install all the dependencies by executing this in the project directory:

```bash
uv sync
```

This is all what is needed regarding dependency management.

### Node.js is required

The webui's JavaScript/CSS bundle (Leaflet, Bootstrap, Vega, …) and the
compiled `.mo` translation files are generated automatically as part of
`uv sync`/`uv build`, not committed to the repository. This means Node.js and
npm need to be on your `PATH` for `uv sync` to succeed — the same
requirement `npm run docs:dev` already has for building this documentation
site.

A normal dev loop needs no manual build step: `uv sync` regenerates both the
JS bundle and the translations. If you only change files under `frontend/`
or a `.po` file, without touching `pyproject.toml`/`uv.lock`, `uv` won't
detect that a resync is needed on its own; force one with:

```bash
uv sync --reinstall-package geo-activity-playground
```

The bundle is mandatory: the server refuses to start when `src/geo_activity_playground/webui/static/dist` doesn't hold the built assets, rather than serving unstyled pages. If you hit that error, install npm and run the resync command above. Starting the program with `python -m geo_activity_playground` bypasses `uv` and therefore never triggers a build; use `uv run geo-activity-playground` instead.

## Set up the pre-commit hook

This project also uses [pre-commit](https://pre-commit.com/) to make sure that every commit is run through some formatters and checkers. If you only want to use the development version but not contribute, you can skip this section.

Install pre-commit:

```bash
uv tool install pre-commit
```

And then set it up in the project directory:

```bash
pre-commit install
pre-commit install --hook-type pre-push
```

The pre-commit hook takes care of formatting, the pre-push hook runs the test suite. See [Run the Tests](run-the-tests.md) for details.

## Open your editor or IDE

For your development environment to properly resolve all the packages, it needs to know about the virtual environment. `uv` creates a `.venv` directory in the project root. Most IDEs will pick it up automatically.

## Starting the program

In order to test your changes, you can run the server from the Git repository like so:

```bash
uv run geo-activity-playground --basedir path/to/your/basedir serve
```

## Committing changes

Do your changes like in any other Python project. Commit them. Before the commit is finalized, the pre-commit hook will run and take care of import order and code formatting. It might happen that the commit command fails. Add the new changes and then try to commit again.

Create a fork on GitHub. Push your code there. Open a pull request.