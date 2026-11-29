import kagglehub

# Download the latest Olist dataset
path = kagglehub.dataset_download(
    "olistbr/brazilian-ecommerce",
    output_dir="data/raw/olist"
)

print("Dataset downloaded successfully!")
print("Path to dataset files:", path)