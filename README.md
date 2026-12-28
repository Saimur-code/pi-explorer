# π Explorer

Search and view 500 million digits of π in Termux.

## Features

1. Search a number
2. Search a word (digit pairs become letters)
3. Letter view
4. Color view
5. Search colors
6. Search black/white patterns
7. Draw a 7x7 logo and find the closest match
8. Digit viewer
9. Round π

## Setup

```
pkg install python curl git -y
git clone https://github.com/Saimur-code/pi-explorer.git
cd pi-explorer
curl -fL --http1.1 -C - -o pi.txt https://huggingface.co/datasets/rubenroy/Digits-of-Pi/resolve/main/500_million_digits.txt
python PIexplorer.py
```

The download is about 500 MB. If it stops, run the `curl` command again to resume.

Digits are from the `rubenroy/Digits-of-Pi` dataset on Hugging Face.
