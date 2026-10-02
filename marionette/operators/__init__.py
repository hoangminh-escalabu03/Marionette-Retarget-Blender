if "bpy" not in locals():
    import bpy
    from . import client_operators
    from . import open_website
    from . import preset_operators
    from . import local_retarget
    from . import mhx

else:
    import importlib
    from . import client_operators
    from . import open_website
    from . import preset_operators

    importlib.reload(client_operators)
    importlib.reload(open_website)
    importlib.reload(preset_operators)
    from . import local_retarget
    importlib.reload(local_retarget)
    from . import mhx
    importlib.reload(mhx)
