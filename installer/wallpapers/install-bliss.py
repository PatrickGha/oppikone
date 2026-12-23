"""Install the official Microsoft Design Bliss wallpaper for personal desktop use."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


URL = "https://microsoft.design/wp-content/uploads/2025/08/microsoft_nostalgic.zip"
MEMBER = "Microsoft_Nostalgic_Windows_Wallpaper_4k.jpg"
SHA256 = "8f9a38bfc0f5670eb8d92e92539719c1086abee4313930f4ad1fd1e7ad6d305e"


def install(destination):
    if destination.is_file():
        with destination.open("rb") as current:
            if hashlib.file_digest(current, "sha256").hexdigest() == SHA256:
                return
    # The published ZIP contains several other wallpapers. Only extract Bliss.
    with tempfile.TemporaryFile() as archive:
        subprocess.run(["wget", "--quiet", "--tries=2", "--timeout=30", "-O", "-", URL],
                       stdout=archive, check=True)
        archive.seek(0)
        with zipfile.ZipFile(archive) as collection:
            picture = collection.read(MEMBER)
    if hashlib.sha256(picture).hexdigest() != SHA256:
        raise ValueError("Microsoftin Bliss-taustakuvan tarkistussumma ei täsmää.")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as output:
            temporary = Path(output.name)
            output.write(picture)
        temporary.chmod(0o644)
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    install(Path(sys.argv[1]))
