from pathlib import Path
from typing import Any

from propgen.blender.fbx_exporter import FbxExporter, create_fbx_exporter
from propgen.blender.lod_maker import LodMaker, create_lod_maker
from propgen.blender.mesh_object_builder import MeshObjectBuilder, create_mesh_object_builder
from propgen.blender.scene_reset import SceneReset, create_scene_reset
from propgen.constants import COLLISION_NAME_PATTERN, COLLISION_PREFIX, LOD_OBJECT_PATTERN
from propgen.services.assembly.prop_assembler import PropAssembler, create_prop_assembler
from propgen.services.build.build_request import BuildRequest
from propgen.services.params.prop_parameter_reader import PropParameterReader, create_prop_parameter_reader
from propgen.services.params.prop_parameters import PropParameters


class BuildPropCommand:
    def __init__(
        self,
        scene: SceneReset,
        reader: PropParameterReader,
        assembler: PropAssembler,
        builder: MeshObjectBuilder,
        lods: LodMaker,
        exporter: FbxExporter,
    ) -> None:
        self._scene = scene
        self._reader = reader
        self._assembler = assembler
        self._builder = builder
        self._lods = lods
        self._exporter = exporter

    def run(self, request: BuildRequest) -> list[Path]:
        parameters = self._reader.read_file(request.params_path)
        collection = self._scene.reset()
        base = self._builder.build(parameters.name, collection, self._assembler.mesh(parameters))
        written = [
            self._exporter.export(
                [base, *self._collision(parameters, collection)], request.lod_path(parameters.name, 0)
            )
        ]
        for lod, ratio in enumerate(parameters.lod_ratios[1:], start=1):
            lod_object = self._lods.make(
                base, LOD_OBJECT_PATTERN.format(name=parameters.name, lod=lod), ratio, collection
            )
            written.append(self._exporter.export([lod_object], request.lod_path(parameters.name, lod)))
        return written

    def _collision(self, parameters: PropParameters, collection: Any) -> list[Any]:
        return [
            self._builder.build_collision(
                COLLISION_NAME_PATTERN.format(prefix=COLLISION_PREFIX, name=parameters.name, index=index),
                collection,
                shape,
            )
            for index, shape in enumerate(self._assembler.collision(parameters))
        ]


def create_build_prop_command() -> BuildPropCommand:
    return BuildPropCommand(
        create_scene_reset(),
        create_prop_parameter_reader(),
        create_prop_assembler(),
        create_mesh_object_builder(),
        create_lod_maker(),
        create_fbx_exporter(),
    )
