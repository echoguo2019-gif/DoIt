from setuptools import setup

APP = ["app.py"]
DATA_FILES = []
OPTIONS = {
    "argv_emulation": False,
    "packages": ["PySide6"],
    "includes": ["database"],
    "frameworks": [
        "/Users/cocobean/miniconda3/envs/doit/lib/libffi.8.dylib",
        "/Users/cocobean/miniconda3/envs/doit/lib/libsqlite3.0.dylib",
    ],
    "plist": {
        "CFBundleName": "DoIt",
        "CFBundleDisplayName": "DoIt",
        "CFBundleIdentifier": "com.personal.doit",
        "CFBundleVersion": "1.0.0",
        "CFBundleShortVersionString": "1.0.0",
        "LSMinimumSystemVersion": "12.0",
        "NSHighResolutionCapable": True,
    },
}

setup(
    name="DoIt",
    app=APP,
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
