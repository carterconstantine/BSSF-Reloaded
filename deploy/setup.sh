# get deps
apt install git curl
curl -LsSf https://astral.sh/uv/install.sh | sh

bash

source "$HOME/.local/bin/env"

cd /srv || exit
git clone https://github.com/carterconstantine/BSSF-Reloaded.git

cd BSSF-Reloaded || exit

cp deploy/score-feed.service /etc/systemd/system/
cp deploy/update-score-feed /usr/local/bin

chmod +x /usr/local/bin/update-score-feed

systemctl daemon-reload
systemctl enable score-feed.service --now

uv sync --locked