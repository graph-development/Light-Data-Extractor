# ======================================================================
# Light Data Extractor for Blender
# Lights that take their color and brightness from your footage.
# Graph Dev
# Bug reports and help: https://github.com/graph-development/Light-Data-Extractor/issues
# ======================================================================

import bpy
from bpy.app.handlers import persistent

from . import core, operators, props, title_buttons, ui
# <gt_updates> The build removes these blocks for extensions.blender.org, which updates add-ons itself.
from . import gt_updates
# </gt_updates>


@persistent
def _on_frame_change(scene, depsgraph=None):
    core.apply_preview(scene)


@persistent
def _on_depsgraph_update(scene, depsgraph):
    # Update the preview when a sample point is moved.
    for update in depsgraph.updates:
        if not update.is_updated_transform or not isinstance(update.id, bpy.types.Object):
            continue
        if update.id.original.get(core.ROLE_KEY) == core.SAMPLE_ROLE:
            if not scene.ldeb.live_preview:
                scene.ldeb.needs_bake = True
            core.apply_preview(scene)
            return


@persistent
def _on_save_pre(*args):
    # The cache path is saved in the file, so move the cache before the file is written.
    # Blender passes the path being saved to; on a first save, bpy.data.filepath is still empty.
    blend_path = next((a for a in args if isinstance(a, str) and a.endswith(".blend")), None)
    for scene in bpy.data.scenes:
        try:
            core.move_cache_next_to_blend(scene, blend_path)
        except OSError:
            pass


_HANDLERS = (
    ("frame_change_post", _on_frame_change),
    ("depsgraph_update_post", _on_depsgraph_update),
    ("save_pre", _on_save_pre),
)


def register():
    props.register()
    operators.register()
    ui.register()
    for name, func in _HANDLERS:
        getattr(bpy.app.handlers, name).append(func)
    # <gt_updates>
    gt_updates.register(__package__)
    # </gt_updates>


def unregister():
    # <gt_updates>
    gt_updates.unregister()
    # </gt_updates>
    for handlers, func in ((getattr(bpy.app.handlers, name), func) for name, func in _HANDLERS):
        if func in handlers:
            handlers.remove(func)
    ui.unregister()
    title_buttons.unregister()
    operators.unregister()
    props.unregister()
