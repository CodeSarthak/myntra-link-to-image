import requests
import re
import json
import os
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import time


class MyntraImageExtractor:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
    def extract_product_id(self, url):
        """Extract product ID from Myntra URL"""
        # Pattern to match product ID in Myntra URLs
        pattern = r'/(\d+)/buy'
        match = re.search(pattern, url)
        if match:
            return match.group(1)
        return None
    
    def get_page_content(self, url):
        """Get the HTML content of the page"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching page: {e}")
            return None
    
    def extract_images_from_html(self, html_content):
        """Extract image URLs from HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        images = []
        
        # Debug: Check if we got a valid page
        title = soup.find('title')
        if title and 'error' in title.text.lower():
            print(f"Warning: Page title suggests an error: {title.text}")
        
        # Look for various image patterns
        image_selectors = [
            'img[src*="assets.myntassets.com"]',
            'img[data-src*="assets.myntassets.com"]',
            'img[src*="myntassets.com"]',
            'img[data-src*="myntassets.com"]',
            'img[src*="myntra"]',
            'img[data-src*="myntra"]',
            'img[src*="constant.myntassets.com"]',
            'img[data-src*="constant.myntassets.com"]'
        ]
        
        for selector in image_selectors:
            img_tags = soup.select(selector)
            for img in img_tags:
                src = img.get('src') or img.get('data-src')
                if src:
                    # Convert relative URLs to absolute
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        src = 'https://www.myntra.com' + src
                    
                    images.append({
                        'url': src,
                        'alt': img.get('alt', ''),
                        'title': img.get('title', '')
                    })
        
        # Also look for images in JSON-LD structured data
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict) and 'image' in data:
                    if isinstance(data['image'], list):
                        for img_url in data['image']:
                            images.append({
                                'url': img_url,
                                'alt': 'Product image from structured data',
                                'title': 'Product image'
                            })
                    elif isinstance(data['image'], str):
                        images.append({
                            'url': data['image'],
                            'alt': 'Product image from structured data',
                            'title': 'Product image'
                        })
            except (json.JSONDecodeError, KeyError):
                continue
        
        # Look for images in other script tags (for dynamic content)
        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string:
                # Look for image URLs in script content
                img_patterns = [
                    r'https://[^"\']*assets\.myntassets\.com[^"\']*\.(?:jpg|jpeg|png|webp)[^"\']*',
                    r'https://[^"\']*myntassets\.com[^"\']*\.(?:jpg|jpeg|png|webp)[^"\']*',
                    r'https://[^"\']*constant\.myntassets\.com[^"\']*\.(?:jpg|jpeg|png|webp)[^"\']*'
                ]
                
                for pattern in img_patterns:
                    matches = re.findall(pattern, script.string)
                    for match in matches:
                        # Clean up the URL
                        url = match.strip('"\'')
                        if url not in [img['url'] for img in images]:
                            images.append({
                                'url': url,
                                'alt': 'Product image from script',
                                'title': 'Product image'
                            })
        
        # Also look for product images in specific data attributes
        product_containers = soup.find_all(['div', 'img'], attrs={'data-product': True})
        for container in product_containers:
            if container.name == 'img':
                src = container.get('src') or container.get('data-src')
                if src and ('assets.myntassets.com' in src or 'myntassets.com' in src):
                    if src not in [img['url'] for img in images]:
                        images.append({
                            'url': src,
                            'alt': container.get('alt', 'Product image'),
                            'title': container.get('title', 'Product image')
                        })
        
        return images
    
    def filter_product_images(self, images):
        """Filter and prioritize product images"""
        product_images = []
        
        for img in images:
            url = img['url'].lower()
            
            # Skip invalid URLs
            if not url.startswith('http'):
                continue
                
            # Skip small images, icons, and non-product images
            skip_keywords = [
                'icon', 'logo', 'banner', 'ad', 'thumb', 'chevron', 
                'arrow', 'button', 'badge', 'return', 'request', 'approval',
                'group', 'retaillabs', 'web/assets', 'constant.myntassets.com',
                'refund', 'app-strip', 'msite', '900x600', 'svg'
            ]
            
            if any(skip in url for skip in skip_keywords):
                continue
            
            # Skip very small images (likely icons)
            if any(size in url for size in ['16x16', '24x24', '32x32', '48x48']):
                continue
            
            # Look for actual product image patterns
            product_patterns = [
                'h_720', 'h_1080', 'h_1500', 'w_540', 'w_720', 'w_1080',
                'product', 'main', 'large', 'zoom', 'detail'
            ]
            
            # Check if URL contains product image patterns
            has_product_pattern = any(pattern in url for pattern in product_patterns)
            
            # Also check if it's a high-resolution image
            is_high_res = any(res in url for res in ['720', '1080', '1500'])
            
            if has_product_pattern or is_high_res:
                product_images.insert(0, img)  # High priority
            else:
                # Only add if it's a valid image URL
                if url.endswith(('.jpg', '.jpeg', '.png', '.webp')):
                    product_images.append(img)
        
        return product_images
    
    # get_best_product_image method removed - functionality moved to smart_image_getter.py
    
    def download_image(self, image_url, filename=None):
        """Download image from URL"""
        try:
            response = self.session.get(image_url, timeout=10)
            response.raise_for_status()
            
            if not filename:
                # Extract filename from URL
                parsed_url = urlparse(image_url)
                filename = os.path.basename(parsed_url.path)
                if not filename or '.' not in filename:
                    filename = f"myntra_product_{int(time.time())}.jpg"
            
            # Ensure filename has proper extension
            if '.' not in filename:
                filename += '.jpg'
            
            # Save image
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            print(f"Image saved as: {filename}")
            return filename
            
        except requests.RequestException as e:
            print(f"Error downloading image: {e}")
            return None
    
    # Screenshot functionality removed for simplicity
    # The smart image getter works well with static HTML extraction
    
    def extract_images(self, url, download=True, screenshot=False):
        """Main method to extract images from Myntra URL"""
        print(f"Processing URL: {url}")
        
        # Extract product ID
        product_id = self.extract_product_id(url)
        if product_id:
            print(f"Product ID: {product_id}")
        
        # Get page content
        html_content = self.get_page_content(url)
        if not html_content:
            print("Failed to fetch page content")
            return []
        
        # Extract images
        images = self.extract_images_from_html(html_content)
        print(f"Found {len(images)} potential images")
        
        # Filter product images
        product_images = self.filter_product_images(images)
        print(f"Filtered to {len(product_images)} product images")
        
        # Download images if requested
        downloaded_files = []
        if download and product_images:
            for i, img in enumerate(product_images[:3]):  # Download top 3 images
                print(f"Downloading image {i+1}: {img['url']}")
                filename = f"myntra_product_{product_id or 'unknown'}_{i+1}.jpg"
                downloaded_file = self.download_image(img['url'], filename)
                if downloaded_file:
                    downloaded_files.append(downloaded_file)
        
        return {
            'images': product_images,
            'downloaded_files': downloaded_files,
            'product_id': product_id
        }


def main():
    # Example usage
    extractor = MyntraImageExtractor()
    
    # Test URL
    url = "https://www.myntra.com/tshirts/h%26m/hm-regular-fit-jersey-top/36173826/buy"
    
    print("Myntra Image Extractor")
    print("=" * 50)
    
    # Extract images and download them
    result = extractor.extract_images(url, download=True, screenshot=True)
    
    print("\nResults:")
    print(f"Product ID: {result['product_id']}")
    print(f"Found {len(result['images'])} product images")
    print(f"Downloaded {len(result['downloaded_files'])} files")
    
    if result['images']:
        print("\nTop product images:")
        for i, img in enumerate(result['images'][:5]):
            print(f"{i+1}. {img['url']}")
            if img['alt']:
                print(f"   Alt: {img['alt']}")


if __name__ == "__main__":
    main()
