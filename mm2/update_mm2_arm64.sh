#!/bin/bash

rm mm2 kdf

# For mm2 binaries of kdf-reloaded release
wget https://github.com/kdf-reloaded/kdf/releases/download/v0.6.0-beta.1/kdf-v0.6.0-beta.1-aarch64-unknown-linux-gnu
mv kdf-v0.6.0-beta.1-aarch64-unknown-linux-gnu kdf 
chmod a+rx kdf
ln -s kdf mm2
