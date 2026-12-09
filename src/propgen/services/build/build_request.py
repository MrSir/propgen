from dataclasses import dataclass
from pathlib import Path

from propgen.constants import LOD_FILE_PATTERN


class BuildRequestError(ValueError):
    pass


@dataclass(frozen=True)
class BuildRequest:
    params_path: Path
    out_dir: Path

    def lod_path(self, name: str, lod: int) -> Path:
        return self.out_dir / LOD_FILE_PATTERN.format(name=name, lod=lod)


class BuildRequestValidator:
    def validate(self, params_path: Path, out_dir: Path) -> BuildRequest:
        resolved = params_path.resolve()
        if not resolved.is_file():
            raise BuildRequestError(f"prop parameter file not found: {resolved}")
        output = out_dir.resolve()
        if output.exists() and not output.is_dir():
            raise BuildRequestError(f"output path is not a folder: {output}")
        return BuildRequest(params_path=resolved, out_dir=output)
