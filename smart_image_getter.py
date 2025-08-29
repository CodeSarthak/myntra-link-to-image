#!/usr/bin/env python3
"""
Smart script to automatically get the best product image from Myntra URL
"""

import sys
import os
import re
from myntra_image_extractor import MyntraImageExtractor

def score_image_url(url, alt_text=""):
    """Score an image URL to determine if it's a product image"""
    url_lower = url.lower()
    alt_lower = alt_text.lower()
    score = 0
    
    # High priority indicators
    if any(pattern in url_lower for pattern in ['h_720', 'h_1080', 'h_1500', 'w_540', 'w_720', 'w_1080']):
        score += 50
    
    # Product-related keywords in URL
    product_keywords = ['product', 'main', 'large', 'zoom', 'detail', 'image']
    for keyword in product_keywords:
        if keyword in url_lower:
            score += 20
    
    # High resolution indicators
    if any(res in url_lower for res in ['720', '1080', '1500']):
        score += 15
    
    # Good file extensions
    if url_lower.endswith(('.jpg', '.jpeg', '.png', '.webp')):
        score += 10
    
    # Product-related alt text
    if any(keyword in alt_lower for keyword in ['product', 'image', 'photo', 'picture']):
        score += 15
    
    # Penalties for non-product images
    skip_keywords = [
        'icon', 'logo', 'banner', 'ad', 'thumb', 'chevron', 'arrow', 'button', 
        'badge', 'return', 'request', 'approval', 'group', 'retaillabs', 
        'web/assets', 'constant.myntassets.com', 'refund', 'app-strip', 
        'msite', '900x600', 'svg', 'scratch', 'ticket', 'burger'
    ]
    
    for keyword in skip_keywords:
        if keyword in url_lower:
            score -= 30
    
    # Penalty for very small images
    if any(size in url_lower for size in ['16x16', '24x24', '32x32', '48x48']):
        score -= 50
    
    # Bonus for assets.myntassets.com (main image CDN)
    if 'assets.myntassets.com' in url_lower:
        score += 5
    
    return score

def get_best_product_image(url):
    """Get the best product image from a Myntra URL"""
    print(f"🔍 Analyzing images from: {url}")
    
    # Create extractor
    extractor = MyntraImageExtractor()
    
    # Get page content
    html_content = extractor.get_page_content(url)
    if not html_content:
        print("❌ Failed to fetch page content")
        return None
    
    # Extract all images
    images = extractor.extract_images_from_html(html_content)
    print(f"Found {len(images)} potential images")
    
    # Score and filter images
    scored_images = []
    for img in images:
        img_url = img['url']
        
        # Skip invalid URLs
        if not img_url.startswith('http'):
            continue
            
        # Skip non-image files
        if not img_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            continue
        
        # Score the image
        score = score_image_url(img_url, img.get('alt', ''))
        
        if score > 0:  # Only include images with positive scores
            scored_images.append({
                'url': img_url,
                'alt': img.get('alt', ''),
                'title': img.get('title', ''),
                'score': score
            })
    
    # Sort by score (highest first)
    scored_images.sort(key=lambda x: x['score'], reverse=True)
    
    print(f"Found {len(scored_images)} candidate images")
    
    if not scored_images:
        print("❌ No suitable product images found")
        return None
    
    # Return the best image
    best_image = scored_images[0]
    print(f"🏆 Best image (score: {best_image['score']}): {best_image['url']}")
    
    return best_image

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 smart_image_getter.py <myntra_url>")
        print("Example: python3 smart_image_getter.py 'https://www.myntra.com/tshirts/h%26m/hm-regular-fit-jersey-top/36173826/buy'")
        sys.exit(1)
    
    url = sys.argv[1].strip()
    
    if 'myntra.com' not in url:
        print("❌ Please provide a valid Myntra URL!")
        sys.exit(1)
    
    print("🖼️  Smart Myntra Image Getter")
    print("=" * 50)
    
    # Get the best image
    best_image = get_best_product_image(url)
    
    if not best_image:
        print("❌ Could not find a suitable product image")
        sys.exit(1)
    
    # Download the image
    extractor = MyntraImageExtractor()
    product_id = extractor.extract_product_id(url)
    filename = f"myntra_product_{product_id or 'best'}.jpg"
    
    print(f"\n⬇️  Downloading best product image...")
    downloaded_file = extractor.download_image(best_image['url'], filename)
    
    if downloaded_file:
        file_size = os.path.getsize(downloaded_file)
        print(f"\n🎉 Success! Best product image saved as: {downloaded_file}")
        print(f"📁 File size: {file_size} bytes")
        print(f"🔗 Direct URL: {best_image['url']}")
        if best_image['alt']:
            print(f"📝 Alt text: {best_image['alt']}")
    else:
        print(f"\n❌ Failed to download image")
        print(f"🔗 You can manually download from: {best_image['url']}")

if __name__ == "__main__":
    main()
