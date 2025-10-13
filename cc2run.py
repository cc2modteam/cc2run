#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path


CC2_DIR = Path("Carrier Command 2")
CC2_EXE = "carrier_command.exe"


parser = argparse.ArgumentParser(description="CC2 Launcher")
parser.add_argument("--cc2", type=Path, help=f"Use this CC2 Install default = {CC2_DIR}", default=CC2_DIR)
parser.add_argument("-d", "--dev", help="Run in -dev mode", default=False, action="store_true")
parser.add_argument("-o", "--out", help="Write the output to a file instead of STDOUT", type=Path)
parser.add_argument("--stream", action="store_true", help="Stream directly, do not buffer/collapse identical lines")
parser.add_argument("EXTRA", type=str, nargs="*", help="Extra options to pass to cc2")


def main():
    opts = parser.parse_args()
    os.chdir(opts.cc2)
    cmdline = [CC2_EXE]
    if opts.dev:
        cmdline.append("-dev")
    outfile = sys.stdout
    if opts.out:
        outfile = open(opts.out, "w")

    if opts.EXTRA:
        cmdline.extend(opts.EXTRA)

    stdout = subprocess.PIPE
    if opts.stream:
        stdout = sys.stdout

    proc = subprocess.Popen(cmdline, shell=False, stdout=stdout, encoding="utf-8")

    if not opts.stream:
        last_line = ""
        last_line_time = 0
        while proc.poll() is None:
            line = proc.stdout.readline().rstrip()
            now = time.monotonic()
            if line != last_line:
                print(line, file=outfile)
                last_line_time = now
                last_line = line
            else:
                if (time.monotonic() - last_line_time) > 10:
                    print(f" -- {int(now)}", file=outfile)
                    last_line_time = now
    else:
        proc.wait()



if __name__ == "__main__":
    main()
