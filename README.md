# Myntra Image Extractor

A Python tool to automatically extract the best product image from Myntra product URLs. This tool intelligently analyzes all images on a product page and selects the highest quality product image.

## Features

- 🖼️ **Smart Image Selection**: Automatically finds and selects the best product image
- 🔍 **Intelligent Filtering**: Filters out icons, logos, and non-product images
- 🎯 **Quality Scoring**: Uses advanced scoring to identify the best product image
- 💾 **Automatic Download**: Downloads the selected image with meaningful filename
- ⚡ **Fast & Simple**: No user input required - just provide the URL

## Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd myntra-link-to-image
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   # or
   pip3 install -r requirements.txt
   ```

3. **Ready to use!** 
   - No additional software required
   - Works with standard Python libraries

## Usage

### Simple Usage

```bash
# Get the best product image from a Myntra URL
python3 smart_image_getter.py "https://www.myntra.com/tshirts/h%26m/hm-regular-fit-jersey-top/36173826/buy"
```

### Python API

```python
from smart_image_getter import get_best_product_image

# Get the best product image from a Myntra URL
url = "https://www.myntra.com/tshirts/h%26m/hm-regular-fit-jersey-top/36173826/buy"
best_image = get_best_product_image(url)

if best_image:
    print(f"Best image URL: {best_image['url']}")
    print(f"Product ID: {best_image['product_id']}")
```

## How It Works

1. **URL Processing**: Extracts product ID from Myntra URLs
2. **Page Fetching**: Downloads the HTML content of the product page
3. **Image Discovery**: Searches for images using multiple methods:
   - Direct `<img>` tags with Myntra asset URLs
   - Lazy-loaded images (`data-src` attributes)
   - Structured data (JSON-LD) containing image URLs
4. **Smart Scoring**: Analyzes each image based on:
   - Resolution (720p, 1080p, etc.)
   - URL patterns (product, main, large, etc.)
   - File extensions and quality
   - Alt text content
5. **Best Image Selection**: Automatically selects the highest-scoring image
6. **Download**: Downloads the selected image with meaningful filename

## File Structure

```
myntra-link-to-image/
├── smart_image_getter.py     # Main script - gets best product image
├── myntra_image_extractor.py # Core extraction engine
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Output

The tool creates a single file with the following naming convention:
- **Product Image**: `myntra_product_{product_id}.jpg`

## Requirements

- Python 3.7+
- Internet connection

## Dependencies

- `requests`: HTTP requests
- `beautifulsoup4`: HTML parsing
- `lxml`: XML/HTML parser

## Troubleshooting

### Common Issues

1. **"No images found"**
   - Check if the URL is accessible
   - Ensure the product page is loading correctly
   - Try a different Myntra product URL

2. **Permission errors**
   - Ensure you have write permissions in the current directory
   - Try running with appropriate permissions

### Debug Mode

To see more detailed output, you can modify the script to add debug prints or use Python's logging module.

## Legal Notice

This tool is for educational and personal use only. Please respect Myntra's terms of service and robots.txt file. Do not use this tool for commercial purposes without proper authorization.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this tool.

## License

This project is open source and available under the MIT License.
