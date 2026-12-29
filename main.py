#modules
import json
import webview
from datetime import datetime
import subprocess
from pathlib import Path

#PathLib(refer to test_scanner.py)
BASE_DIR = Path(__file__).resolve().parent
ROM_DIR = BASE_DIR / "roms"

htmlFile = BASE_DIR / "UI" / "index.html"

RETROARCH_DIR = Path("D:/Projects/For Embassy/Arcadia/RetroArch")

SETTINGS_FILE = BASE_DIR / "settings.json"
DEFAULTS = {"volume": 80, "fullscreen": False, "skip_intro": False, "rom_dir": str(ROM_DIR), "retroarch_dir": str(RETROARCH_DIR)}

def load_settings():
    data = dict(DEFAULTS)
    if SETTINGS_FILE.exists():
        try:
            data.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
        except ValueError:
            pass
    return data

def write_settings(new_data):
    data = load_settings()
    data.update(new_data)
    SETTINGS_FILE.write_text(json.dumps(data,indent=2),encoding="utf-8")

def folder_setting(key,default):
    saved = load_settings().get(key)
    if saved and Path(saved).is_dir():
        return Path(saved)
    return default


CORES = {
    "snes":"snes9x_libretro.dll",
    "nes":"nestopia_libretro.dll",
    "n64":"mupen64plus_next_libretro.dll",
    "gb": "mgba_libretro.dll",
    "gbc": "mgba_libretro.dll",
    "gba":"mgba_libretro.dll",
    "nds":"melonds_libretro.dll",
    "wii":"dolphin_libretro.dll",
    "gamecube":"dolphin_libretro.dll",
    "cps3":"fbalpha2012_cps3_libretro.dll",
    "dreamcast":"flycast_libretro.dll",
    "32x":"picodrive_libretro.dll",
    "genesis":"picodrive_libretro.dll",
    "megadrive":"picodrive_libretro.dll",
    "saturn":"mednafen_saturn_libretro.dll",
    "ps":"mednafen_psx_hw_libretro.dll",
    "psp":"ppsspp_libretro.dll",
    "ps2":"pcsx2_libretro.dll"
}

EXTENSIONS = {
    "snes":[".sfc",".smc",".swc",".fig",".zip"],
    "nes":[".fds",".nes",".unf",".unif",".zip"],
    "n64":[".z64",".n64",".v64",".zip"],
    "gb":[".gb",".zip"],
    "gbc":[".gbc",".zip"],
    "gba":[".gba",".zip"],
    "nds":[".nds",".zip"],
    "wii":[".iso",".wbfs",".rvz",".wad",".gcz"],
    "gamecube":[".iso",".gcm",".gcz",".rvz",".ciso"],
    "cps3":[".zip"],
    "dreamcast":[".gdi",".cdi",".chd",".cue",".m3u"],
    "32x":[".32x",".zip"],
    "genesis":[".md",".gen",".smd",".bin",".zip"],
    "megadrive":[".md",".gen",".smd",".bin",".zip"],
    "saturn":[".cue",".chd",".ccd",".m3u"],
    "ps":[".cue",".chd",".pbp",".m3u",".ccd"],
    "psp":[".iso",".cso",".pbp"],
    "ps2":[".iso",".cso",".chd"]
}

COVER_IMAGES = [".png",".jpg",".jpeg",".webp"]

def find_cover(system_dir,title):
    covers_dir = system_dir / "covers"
    for cover_type in COVER_IMAGES:
        cover  = covers_dir / (title + cover_type)
        if cover.is_file():
            return str(cover.resolve())
    return 

# Launcher
class launcherApi:
    def get_games(self):
        rom_dir = folder_setting("rom_dir",ROM_DIR)
        games_list = []
        if not rom_dir.is_dir():
            return games_list

        for system in CORES:
            system_dir = rom_dir / system
            if not system_dir.is_dir():
                continue
            
            for file in system_dir.rglob("*"):
                if file.is_file() and file.suffix.lower() in EXTENSIONS[system]:
                    games_list.append({
                        "title": file.stem,
                        "system": system,
                        "path" : str(file.resolve()),
                        "cover": find_cover(system_dir,file.stem)
                    })
        return games_list
            

    def launch_game(self,extension,rom_path):
        core_file = CORES.get(extension)
        if not core_file:
            return

        retroarch_dir = folder_setting("retroarch_dir",RETROARCH_DIR)
        retroarch_exe = retroarch_dir / "retroarch.exe"
        cores_dir = retroarch_dir / "CORES"
        core_path = cores_dir / core_file
        cmd = [
            str(retroarch_exe), "-L", str(core_path),rom_path,"-f"
        ]

        subprocess.run(cmd)

    def get_settings(self):
        return load_settings()

    def save_settings(self, data):
        write_settings(data)

    def toggle_fullscreen(self):
        webview.windows[0].toggle_fullscreen()

    def pick_rom_folder(self):
        result = webview.windows[0].create_file_dialog(webview.FileDialog.FOLDER)
        return result[0] if result else None
    

    #def shutdown(self):
       # subprocess.run(["sudo","poweroff"])

   # def reboot(self):
        #subprocess.run(["sudo","reboot"])

                #the code block below are kept because of fraud checks, the block is no more in use due to iso conflicts
                #emulatorName = None
                #if extension == ".sfc" or extension == ".smc" or extension == ".swc" or extension == ".fig":
                #    emulatorName = "snes"
                #elif extension == ".nes" or extension == ".fds" or extension == ".unf" or extension == ".unif":
                #    emulatorName = "nes"
                #elif extension == ".z64" or extension == ".n64" or extension == ".v64":
                #    emulatorName = "n64"
                #elif extension == ".gba":
                #    emulatorName = "gba"
                #elif extension == ".nds" or extension == ".ids":
                #    emulatorName = "nds"
                #elif extension == ".gcm" or extension == ".gcz":
                #    emulatorName = "gamecube"
                #elif extension == ".wbfs" or extension == ".iso" or extension == ".rvz" or extension == ".wad":
                #    emulatorName = "wii"
                #elif extension == ".chd" or extension == ".cue" or extension == ".cue":
                #    emulatorName = "ps"
                #if emulatorName is not None:
                    #game_info={
                        #"title": file.stem,
                        #"system": emulatorName,
                        #"path" : str(file.resolve())
                    #}
                    #games_list.append(game_info)
                #for game in games_list:
                    #print(f"Title:{game['title']}, Console:{game['system']}")

#WebView

settings = load_settings()
window = webview.create_window(
    title = "Arcadia",
    url= str(htmlFile),
    width=1440, height=1024,
    min_size=(720, 512),
    background_color="#000000",
    js_api = launcherApi(),
    fullscreen=settings["fullscreen"],
)

webview.start(debug=True)
