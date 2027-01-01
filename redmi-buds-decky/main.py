import asyncio
import json
import os

import decky

PYTHON = "/usr/bin/python3"
SCRIPT = os.path.join(decky.DECKY_PLUGIN_DIR, "buds.py")
TIMEOUT = 25


class Plugin:
    lock = asyncio.Lock()  # una sola conexion de control a la vez

    async def _main(self):
        decky.logger.info("Redmi Buds cargado")

    async def _unload(self):
        pass

    async def status(self):
        return await self._run("status")

    async def set_option(self, key: str, value: str):
        return await self._run("set", str(key), str(value))

    async def _run(self, *args):
        # Se usa el Python del sistema: el que trae Decky puede no incluir Bluetooth,
        # y sus bibliotecas (LD_LIBRARY_PATH) no deben llegar a otros programas.
        env = {k: v for k, v in os.environ.items() if k not in ("LD_LIBRARY_PATH", "LD_PRELOAD")}
        async with self.lock:
            process = None
            try:
                process = await asyncio.create_subprocess_exec(
                    PYTHON, "-I", SCRIPT, *args, env=env,
                    stdin=asyncio.subprocess.DEVNULL,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                out, err = await asyncio.wait_for(process.communicate(), TIMEOUT)
                if process.returncode:
                    raise RuntimeError(err.decode(errors="replace")[-800:])
                result = json.loads(out)
            except Exception as e:
                if process and process.returncode is None:
                    process.kill()
                    await process.wait()
                decky.logger.error("Fallo en %s: %r", args, e)
                return {"connected": False, "reason": "internal", "detail": repr(e)}
        if result.get("reason") in ("no_response", "rejected", "bad_request") or result.get("error"):
            decky.logger.warning("%s: %s", args, result)
        return result
