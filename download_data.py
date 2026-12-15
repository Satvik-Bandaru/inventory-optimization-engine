import kagglehub
from pathlib import Path

kagglehub.login()

BASE_DIR = Path(__file__).resolve().parent

data_dir = BASE_DIR / "data"
data_dir.mkdir(exist_ok=True)

path = kagglehub.competition_download(
    "m5-forecasting-accuracy",
    output_dir=str(data_dir)
)

print("Download successful!")
print("Dataset location:", path)
