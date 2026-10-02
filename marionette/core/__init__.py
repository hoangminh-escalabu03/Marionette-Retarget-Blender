if "bpy" not in locals():
    import bpy
    from . import client
    from . import icon_manager
    from . import message_handler
    from . import preset_storage
    from . import stream
else:
    import importlib
    from . import client
    from . import icon_manager
    from . import message_handler
    from . import preset_storage
    from . import stream

    importlib.reload(client)
    importlib.reload(icon_manager)
    importlib.reload(message_handler)
    importlib.reload(preset_storage)
    importlib.reload(stream)
