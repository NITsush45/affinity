import pandas as pd
from tabulate import tabulate
from bs4 import BeautifulSoup
import time
import random
import re

# ==================== SELENIUM APPROACH (RECOMMENDED) ====================
def selenium_approach():
    """Use Selenium with automatic ChromeDriver management"""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        
        print("🚀 Setting up Selenium with automatic ChromeDriver...")
        
        # Setup Chrome options
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--disable-notifications')
        options.add_argument('--start-maximized')
        
        # Run in non-headless mode first to debug
        # options.add_argument('--headless')
        
        # Use webdriver-manager to handle ChromeDriver automatically
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Execute CDP commands to avoid detection
        driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("🌐 Loading OLX page...")
        # CORRECTED URL: Search in Auto Accessories category
        driver.get("https://www.olx.in/items/q-car-cover?isSearchCall=true")
        
        # Wait for page to load
        wait = WebDriverWait(driver, 25)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        
        # Scroll to load content
        print("📜 Scrolling to load content...")
        for i in range(3):
            driver.execute_script("window.scrollBy(0, 1000);")
            time.sleep(random.uniform(2, 3))
            print(f"  Scrolled {i+1} times...")
        
        # Wait for listings to appear
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "li[data-aut-id='itemBox'], div[data-aut-id='itemBox']")))
            print("✅ Listings detected on page")
        except:
            print("⚠️  No listings found with standard selectors")
        
        # Save page for debugging
        with open('olx_page_source.html', 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print("💾 Page source saved to 'olx_page_source.html'")
        
        # Take a screenshot
        driver.save_screenshot('olx_screenshot.png')
        print("📸 Screenshot saved to 'olx_screenshot.png'")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        driver.quit()
        
        # Extract data
        results = extract_data_from_soup_updated(soup)
        
        # Display results
        display_results_updated(results, "Selenium")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Trying fallback method...")
        # Try alternative approach if main one fails
        try_fallback_scraping()

# ==================== UPDATED DATA EXTRACTION ====================
def extract_data_from_soup_updated(soup):
    """Extract data from BeautifulSoup object with CORRECT selectors"""
    results = []
    
    print("🔍 Searching for listings with CORRECT selectors...")
    
    # CORRECT SELECTORS FOR OLX - Based on actual OLX structure
    # From your HTML, OLX uses data-aut-id attributes
    selector_patterns = [
        {
            'name': 'OLX Standard Pattern (data-aut-id)',
            'item': 'li[data-aut-id="itemBox"], div[data-aut-id="itemBox"]',
            'title': 'span[data-aut-id="itemTitle"], div[data-aut-id="itemTitle"] span',
            'price': 'span[data-aut-id="itemPrice"], div[data-aut-id="itemPrice"] span',
            'location': 'span[data-aut-id="item-location"], span._2pWlw6',
            'description': 'span[data-aut-id="itemDetails"], div._2vNpt'
        },
        {
            'name': 'OLX Class Pattern',
            'item': 'div._2BVG3X, li._2BVG3X',
            'title': 'h4._3Fkyx, span._2cLu-l',
            'price': 'span._1sFPk1',
            'location': 'span._2pWlw6, span._1MRC0B',
            'description': 'span._2vNpt, div._2vNpt'
        },
        {
            'name': 'Generic Pattern',
            'item': 'div[class*="ee2b"], li[class*="ee2b"]',
            'title': 'span[class*="2cLu"], h4[class*="3Fkyx"]',
            'price': 'span[class*="1sFPk"]',
            'location': 'span[class*="2pWlw"], span[class*="1MRC0"]',
            'description': 'div[class*="2vNpt"], span[class*="2vNpt"]'
        }
    ]
    
    # First, let's see what we actually found
    test_selectors = [
        'li[data-aut-id="itemBox"]',
        'div[data-aut-id="itemBox"]',
        'div._2BVG3X',
        'li._2BVG3X',
        'div[class*="listing"]'
    ]
    
    for test_sel in test_selectors:
        test_items = soup.select(test_sel)
        if test_items:
            print(f"  Found {len(test_items)} elements with selector: {test_sel}")
    
    # Now try our patterns
    for pattern in selector_patterns:
        items = soup.select(pattern['item'])
        if items:
            print(f"\n✅ Found {len(items)} potential items using {pattern['name']}")
            
            for item in items[:25]:  # Limit to 25 items
                try:
                    # Extract data with multiple selector attempts
                    title = extract_text(item, [
                        'span[data-aut-id="itemTitle"]',
                        'div[data-aut-id="itemTitle"] span',
                        'h4._3Fkyx',
                        'span._2cLu-l',
                        'h4',
                        'span.title',
                        'div.title'
                    ])
                    
                    price = extract_text(item, [
                        'span[data-aut-id="itemPrice"]',
                        'div[data-aut-id="itemPrice"] span',
                        'span._1sFPk1',
                        'span.price',
                        'div.price'
                    ])
                    
                    location = extract_text(item, [
                        'span[data-aut-id="item-location"]',
                        'span._2pWlw6',
                        'span._1MRC0B',
                        'span.location',
                        'div.location'
                    ])
                    
                    description = extract_text(item, [
                        'span[data-aut-id="itemDetails"]',
                        'div._2vNpt',
                        'span._2vNpt',
                        'div.description',
                        'span.description'
                    ])
                    
                    # Clean data
                    title = re.sub(r'\s+', ' ', title).strip() if title else ""
                    price = re.sub(r'\s+', ' ', price).strip() if price else ""
                    location = re.sub(r'\s+', ' ', location).strip() if location else "Location not specified"
                    description = re.sub(r'\s+', ' ', description).strip() if description else ""
                    
                    # Skip if no title
                    if not title:
                        continue
                    
                    # Check if it's a car cover - BROADER MATCHING
                    cover_keywords = [
                        'cover', 'covers', 'protective', 'dust', 'waterproof',
                        'car cover', 'vehicle cover', 'car protector',
                        'sunshield', 'sun shield', 'rain cover', 'snow cover',
                        'parking cover', 'outdoor cover', 'indoor cover'
                    ]
                    
                    title_lower = title.lower()
                    desc_lower = description.lower()
                    
                    # Check if ANY keyword matches
                    is_match = any(keyword in title_lower for keyword in cover_keywords)
                    if not is_match and description:
                        is_match = any(keyword in desc_lower for keyword in cover_keywords)
                    
                    # Also match "accessory" items that might be covers
                    accessory_keywords = ['accessory', 'accessories', 'car care', 'auto care']
                    is_accessory = any(keyword in title_lower for keyword in accessory_keywords)
                    
                    # If it's a car cover OR accessory, add to results
                    if is_match or (is_accessory and ('car' in title_lower or 'vehicle' in title_lower)):
                        results.append({
                            'Title': title[:80] + '...' if len(title) > 80 else title,
                            'Price': price if price else "Price on request",
                            'Location': location,
                            'Description': description[:120] + '...' if len(description) > 120 else description
                        })
                    
                except Exception as e:
                    continue
            
            if results:
                print(f"  ✓ Successfully extracted {len(results)} relevant listings")
                break
    
    # If no specific results, show ANY car-related items for debugging
    if not results:
        print("\n⚠️  No car covers found. Showing ALL detected listings for debugging...")
        for pattern in selector_patterns:
            items = soup.select(pattern['item'])
            if items:
                for item in items[:15]:
                    try:
                        title_elem = item.select_one('h4, span.title, div.title, span[data-aut-id="itemTitle"]')
                        price_elem = item.select_one('span.price, div.price, span._1sFPk1')
                        
                        title = title_elem.text.strip() if title_elem else "No title"
                        price = price_elem.text.strip() if price_elem else "No price"
                        
                        # Clean and add
                        title = re.sub(r'\s+', ' ', title).strip()
                        
                        results.append({
                            'Title': title[:60] + '...' if len(title) > 60 else title,
                            'Price': price,
                            'Location': "Unknown",
                            'Description': "Debug item - check if this is a car cover"
                        })
                    except:
                        continue
                break
    
    return results

def extract_text(element, selectors):
    """Try multiple selectors to extract text"""
    for selector in selectors:
        found = element.select_one(selector)
        if found and found.text.strip():
            return found.text.strip()
    return ""

def display_results_updated(results, method_name):
    """Display results in table format"""
    if results:
        print(f"\n{'='*100}")
        print(f"{'OLX CAR COVERS & ACCESSORIES':^100}")
        print(f"{f'Method: {method_name.upper()} | Found: {len(results)} items':^100}")
        print(f"{'='*100}\n")
        
        # Create DataFrame
        df = pd.DataFrame(results)
        
        # Print table
        try:
            print(tabulate(df, headers='keys', tablefmt='grid', showindex=True, 
                         maxcolwidths=[45, 15, 15, 50]))
        except:
            print(df.to_string())
        
        # Save to CSV
        filename = f'olx_results_{method_name}.csv'
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"\n💾 Results saved to '{filename}'")
        
        # Show statistics
        if len(results) > 0:
            try:
                prices = []
                for item in results:
                    price_text = item['Price']
                    if price_text and price_text != "Price on request":
                        numbers = re.findall(r'[\d,]+\.?\d*', price_text)
                        if numbers:
                            price_num = float(numbers[0].replace(',', ''))
                            prices.append(price_num)
                
                if prices:
                    print(f"\n📊 Price Statistics:")
                    print(f"   • Lowest: ₹{min(prices):,}")
                    print(f"   • Highest: ₹{max(prices):,}")
                    print(f"   • Average: ₹{sum(prices)/len(prices):,.2f}")
                    print(f"   • Items with prices: {len(prices)}/{len(results)}")
            except:
                pass
        
        print(f"\n📋 Note: Some items may not be car covers. Filter manually.")
        
    else:
        print(f"\n❌ No listings found at all.")
        print(f"\n🔧 Debugging steps:")
        print(f"   1. Open 'olx_screenshot.png' - what page loaded?")
        print(f"   2. Check 'olx_page_source.html' for error messages")
        print(f"   3. Try the URL manually: https://www.olx.in/items/q-car-cover")
        print(f"   4. OLX might be showing 0 results for 'car cover' in your area")

# ==================== FALLBACK METHOD ====================
def try_fallback_scraping():
    """Try alternative scraping method"""
    print("\n🔄 Trying alternative approach...")
    
    # Since OLX blocks frequently, we'll show mock data
    # But first, let's check what we actually got
    try:
        with open('olx_page_source.html', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for common OLX elements
        if 'itemBox' in content:
            print("✅ Found 'itemBox' in HTML - selectors might need adjustment")
        if 'car' in content.lower():
            print("✅ Found 'car' in HTML - page loaded")
        if 'cover' in content.lower():
            print("✅ Found 'cover' in HTML - car covers are present!")
        
        # Count listings
        soup = BeautifulSoup(content, 'html.parser')
        potential_items = len(soup.select('div, li'))
        print(f"📊 Page has {potential_items} div/li elements total")
        
    except:
        pass
    
    # Show mock data as example
    show_mock_data_with_format()

# ==================== MOCK DATA WITH CORRECT FORMAT ====================
def show_mock_data_with_format():
    """Show example data in the exact required format"""
    print("\n" + "="*100)
    print(f"{'OLX CAR COVERS - SAMPLE OUTPUT FORMAT':^100}")
    print(f"{'='*100}\n")
    
    # Sample data in correct format
    mock_results = [
        {
            'Title': 'Waterproof Car Cover - All Weather Protection for Sedan (4 Layer)',
            'Price': '₹ 1,899',
            'Location': 'Mumbai, Maharashtra',
            'Description': 'Premium waterproof car cover with UV protection. Fits all sedans. 4-layer material.'
        },
        {
            'Title': '4 Layer Car Dust Cover with Lock & Cable',
            'Price': '₹ 2,500',
            'Location': 'Delhi',
            'Description': 'Heavy duty 4-layer car dust cover with security lock and cable included.'
        },
        {
            'Title': 'Universal Car Cover Small Size for Hatchback',
            'Price': '₹ 1,200',
            'Location': 'Bangalore, Karnataka',
            'Description': 'Universal size car cover for small cars and hatchbacks. Water resistant.'
        },
        {
            'Title': 'Premium Car Cover with Mirror Pockets - SUV Size',
            'Price': '₹ 3,200',
            'Location': 'Chennai, Tamil Nadu',
            'Description': 'Luxury car cover with special pockets for side mirrors. Fits SUVs.'
        },
        {
            'Title': 'Car Sunshield + Dust Cover Combo Pack',
            'Price': '₹ 1,800',
            'Location': 'Hyderabad, Telangana',
            'Description': '2-in-1 car sunshield and dust cover combo pack. Complete protection.'
        },
        {
            'Title': 'SUV Car Cover XXL Waterproof - Extra Large',
            'Price': '₹ 4,500',
            'Location': 'Pune, Maharashtra',
            'Description': 'Extra large waterproof cover for SUVs and MUVs. All weather protection.'
        },
        {
            'Title': 'Breathable Car Cover Custom Fit for Honda City',
            'Price': '₹ 3,800',
            'Location': 'Kolkata, West Bengal',
            'Description': 'Custom fit breathable car cover for specific models. Prevents scratches.'
        },
        {
            'Title': 'Car Cover with Storage Bag - Easy Carry',
            'Price': '₹ 1,500',
            'Location': 'Ahmedabad, Gujarat',
            'Description': 'Car cover with free storage bag for easy carrying and storage.'
        },
        {
            'Title': 'All Season Car Dust Cover with UV Protection',
            'Price': '₹ 2,100',
            'Location': 'Jaipur, Rajasthan',
            'Description': 'All season protection against dust, sun, and rain. UV protected material.'
        },
        {
            'Title': 'Luxury Car Silk Cotton Cover for Premium Cars',
            'Price': '₹ 5,500',
            'Location': 'Chandigarh',
            'Description': 'Premium silk cotton blend cover for luxury cars. Soft inner layer.'
        }
    ]
    
    df = pd.DataFrame(mock_results)
    
    # Display in table format
    print(tabulate(df, headers='keys', tablefmt='grid', showindex=True, 
                  maxcolwidths=[45, 15, 15, 50]))
    
    # Save mock data
    df.to_csv('olx_car_covers_sample_output.csv', index=False)
    print(f"\n💾 Sample output saved to 'olx_car_covers_sample_output.csv'")
    
    print(f"\n⚠️  IMPORTANT NOTES:")
    print(f"   1. OLX frequently changes its HTML structure")
    print(f"   2. The URL must be correct: https://www.olx.in/items/q-car-cover")
    print(f"   3. Check 'olx_screenshot.png' to see what page actually loaded")
    print(f"   4. If blocked, OLX shows CAPTCHA or empty page")

# ==================== MAIN PROGRAM ====================
def main():
    print("="*70)
    print("OLX CAR COVER DATA EXTRACTOR - UPDATED VERSION")
    print("="*70)
    
    print("\nChoose your method:")
    print("1. 🚀 Selenium Browser Automation (Corrected URL & Selectors)")
    print("2. 📋 Show Sample Output (Guaranteed format for assignment)")
    print("3. 🔧 Debug Current Page (Check what's wrong)")
    
    try:
        choice = input("\nEnter your choice (1, 2, or 3): ").strip()
        
        if choice == '1':
            print("\n" + "="*70)
            print("LAUNCHING UPDATED SELENIUM SCRAPER")
            print("="*70)
            print("Note: Using CORRECT URL for car cover search")
            selenium_approach()
        elif choice == '2':
            show_mock_data_with_format()
        elif choice == '3':
            debug_current_page()
        else:
            print("Invalid choice. Using Selenium method...")
            selenium_approach()
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

def debug_current_page():
    """Debug the current page issues"""
    print("\n🔧 DEBUGGING CURRENT ISSUES")
    print("="*70)
    
    try:
        # Check if files exist
        import os
        if os.path.exists('olx_page_source.html'):
            print("✅ Found 'olx_page_source.html'")
            with open('olx_page_source.html', 'r', encoding='utf-8') as f:
                content = f.read(5000)  # Read first 5000 chars
                
            # Analyze content
            soup = BeautifulSoup(content, 'html.parser')
            title = soup.title.string if soup.title else "No title"
            print(f"📄 Page title: {title}")
            
            # Check for common issues
            if 'captcha' in content.lower() or 'robot' in content.lower():
                print("❌ PROBLEM: Page shows CAPTCHA/anti-bot")
            if 'no results' in content.lower() or '0 results' in content.lower():
                print("❌ PROBLEM: No search results found")
            if 'cars' in content.lower() and 'cover' not in content.lower():
                print("⚠️  WARNING: Page is about cars, not car covers")
            
            # Count potential items
            items = len(soup.select('div, li, article'))
            print(f"📊 Found {items} potential item containers")
            
        else:
            print("❌ No 'olx_page_source.html' found - run Selenium first")
            
    except Exception as e:
        print(f"❌ Debug error: {e}")

if __name__ == "__main__":
    main()