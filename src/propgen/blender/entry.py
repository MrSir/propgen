import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import argparse

from propgen.constants import ARGUMENT_SEPARATOR, ERROR_EXIT_CODE
from propgen.services.build.build_request import BuildRequest, BuildRequestError, BuildRequestValidator
from propgen.services.geometry.vector_math import DegenerateVectorError
from propgen.services.params.field_reader import PropParameterError


def script_arguments(argv: list[str]) -> list[str]:
    if ARGUMENT_SEPARATOR not in argv:
        return []
    return argv[argv.index(ARGUMENT_SEPARATOR) + 1 :]


def parse_request(argv: list[str]) -> BuildRequest:
    parser = argparse.ArgumentParser(prog="propgen.blender.entry")
    parser.add_argument("--params", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    options = parser.parse_args(script_arguments(argv))
    return BuildRequestValidator().validate(options.params, options.out)


def build(request: BuildRequest) -> None:
    from propgen.blender.build_prop_command import create_build_prop_command

    for path in create_build_prop_command().run(request):
        print(f"wrote {path}")


def main(argv: list[str]) -> int:
    try:
        build(parse_request(argv))
    except (BuildRequestError, PropParameterError, DegenerateVectorError) as error:
        print(f"error: {error}", file=sys.stderr)
        return ERROR_EXIT_CODE
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
