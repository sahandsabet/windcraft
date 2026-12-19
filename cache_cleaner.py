import os, shutil, getpass
username = getpass.getuser()

no_redownload_paths = [
    r"C:\Users\{0}\.lunarclient\logs",
    r"C:\Users\{0}\.lunarclient\mx-cache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\blob_storage",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Cache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Code Cache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Crashpad",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\DawnCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\DawnGraphiteCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\DawnWebGPUCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\GPUCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Local Storage",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Network",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\sentry",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Partitions",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Session Storage",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Shared Dictionary",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\shared_proto_db",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\VideoDecodeStats",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\WebStorage",
    r"C:\Users\{0}\AppData\Roaming\launcher\blob_storage",
    r"C:\Users\{0}\AppData\Roaming\launcher\Cache",
    r"C:\Users\{0}\AppData\Roaming\launcher\Code Cache",
    r"C:\Users\{0}\AppData\Roaming\launcher\Crashpad",
    r"C:\Users\{0}\AppData\Roaming\launcher\DawnCache",
    r"C:\Users\{0}\AppData\Roaming\launcher\GPUCache",
    r"C:\Users\{0}\AppData\Roaming\launcher\Local Storage",
    r"C:\Users\{0}\AppData\Roaming\launcher\logs",
    r"C:\Users\{0}\AppData\Roaming\launcher\Network",
    r"C:\Users\{0}\AppData\Roaming\launcher\sentry",
    r"C:\Users\{0}\AppData\Roaming\launcher\Session Storage",
    r"C:\Users\{0}\AppData\Roaming\launcher\Shared Dictionary",
    r"C:\Users\{0}\AppData\Roaming\launcher\WebStorage",
    r"C:\Users\{0}\AppData\Roaming\Code\blob_storage",
    r"C:\Users\{0}\AppData\Roaming\Code\Cache",
    r"C:\Users\{0}\AppData\Roaming\Code\CachedData",
    r"C:\Users\{0}\AppData\Roaming\Code\CachedExtensionVSIXs",
    r"C:\Users\{0}\AppData\Roaming\Code\CachedProfilesData",
    r"C:\Users\{0}\AppData\Roaming\Code\Code Cache",
    r"C:\Users\{0}\AppData\Roaming\Code\Crashpad",
    r"C:\Users\{0}\AppData\Roaming\Code\DawnCache",
    r"C:\Users\{0}\AppData\Roaming\Code\DawnGraphiteCache",
    r"C:\Users\{0}\AppData\Roaming\Code\DawnWebGPUCache",
    r"C:\Users\{0}\AppData\Roaming\Code\GPUCache",
    r"C:\Users\{0}\AppData\Roaming\Code\Local Storage",
    r"C:\Users\{0}\AppData\Roaming\Code\logs",
    r"C:\Users\{0}\AppData\Roaming\Code\Network",
    r"C:\Users\{0}\AppData\Roaming\Code\Session Storage",
    r"C:\Users\{0}\AppData\Roaming\Code\Shared Dictionary",
    r"C:\Users\{0}\AppData\Roaming\Code\WebStorage",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\logs",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\webcache2",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\assets\skins",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\assets\log_configs"
]

redownload_paths = [
    r"C:\Users\{0}\AppData\Roaming\.minecraft\server-resource-packs"
]

lunar_paths = [
    r"C:\Users\{0}\.lunarclient\offline",
    r"C:\Users\{0}\.lunarclient\launcher-cache",
    r"C:\Users\{0}\.lunarclient\game-cache",
    r"C:\Users\{0}\.lunarclient\textures"
]
no_redownload_paths = [path.format(username) for path in no_redownload_paths]
redownload_paths = [path.format(username) for path in redownload_paths]

def delete_paths(paths):
    deleted=[]
    for path in paths:
        if os.path.exists(path):
            try:
                shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
                deleted.append(path)
            except OSError:
                pass
    return deleted

def delete_no_redownload():
    return delete_paths(no_redownload_paths)

def delete_all():
    return delete_paths(no_redownload_paths + redownload_paths)

def delete_lunar():
    return delete_paths(lunar_paths)
