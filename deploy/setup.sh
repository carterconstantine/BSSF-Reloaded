apt update
apt install git curl
curl -LsSf https://astral.sh/uv/install.sh | sh

source "$HOME/.local/bin/env"

cd /srv || exit
git clone https://github.com/carterconstantine/BSSF-Reloaded.git

cd BSSF-Reloaded || exit

uv sync --locked

cp deploy/score-feed.service /etc/systemd/system/
cp deploy/update-score-feed /usr/local/bin

chmod +x /usr/local/bin/update-score-feed

systemctl daemon-reload
systemctl enable score-feed.service

echo "BOT_TOKEN=" >> .env

echo "please set up .env file in /src/BSSF-Reloaded then run systemctl start score-feed.service"

exec bash