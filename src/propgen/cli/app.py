from pathlib import Path
from typing import Annotated, NoReturn

import typer

from propgen.constants import BLENDER_PATH_ENVIRONMENT_VARIABLE, ERROR_EXIT_CODE
from propgen.services.build.blender_launcher import BlenderLaunchError, create_blender_launcher
from propgen.services.build.build_request import BuildRequestError, BuildRequestValidator
from propgen.services.geometry.vector_math import DegenerateVectorError
from propgen.services.params.field_reader import PropParameterError
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from propgen.services.review.prop_report import create_prop_report

app = typer.Typer(no_args_is_help=True, add_completion=False)


def fail(error: Exception) -> NoReturn:
    typer.echo(f"error: {error}", err=True)
    raise typer.Exit(ERROR_EXIT_CODE)


@app.command(help="Build a prop into FBX files with Blender.")
def build(
    params: Annotated[Path, typer.Option(help="Prop parameter JSON file")],
    out: Annotated[Path, typer.Option(help="Folder for the FBX files")],
    blender: Annotated[
        Path | None,
        typer.Option(envvar=BLENDER_PATH_ENVIRONMENT_VARIABLE, help="Blender executable"),
    ] = None,
) -> None:
    try:
        request = BuildRequestValidator().validate(params, out)
        create_prop_parameter_reader().read_file(request.params_path)
        exit_code = create_blender_launcher().launch(blender, request)
    except (BuildRequestError, PropParameterError, BlenderLaunchError, OSError, ValueError) as error:
        fail(error)
    raise typer.Exit(exit_code)


@app.command(help="Print the vertex, triangle and slot counts of a prop, without Blender.")
def report(params: Annotated[Path, typer.Argument(help="Prop parameter JSON file")]) -> None:
    try:
        text = create_prop_report().format(create_prop_parameter_reader().read_file(params))
    except (PropParameterError, DegenerateVectorError, OSError, ValueError) as error:
        fail(error)
    typer.echo(text)
