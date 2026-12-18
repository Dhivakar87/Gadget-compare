import hashlib
from urllib.parse import quote_plus
from .models import Product, ProductImage, ShopPrice, VariantPrice

P, C, CM, IM = 'Poorvika', 'Croma', 'Chennai Mobiles', 'iMobiles'
SHOPS = [P, C, CM, IM]

# category, name, brand, specs, rating, emoji, colors, storages, prices
DATA = [
    ('Mobiles', 'iPhone 15', 'Apple', '128GB | A16 Bionic | 48MP camera', 4.7, '📱',
     'Black,Blue,Pink,Yellow', '128GB,256GB,512GB', {P: 68500, C: 69490, CM: 69900, IM: 70200}),
    ('Mobiles', 'Samsung Galaxy S24', 'Samsung', '256GB | Exynos 2400 | 50MP camera', 4.6, '📱',
     'Onyx Black,Marble Gray,Amber Yellow', '128GB,256GB,512GB', {P: 73990, C: 74500, CM: 74999, IM: 75500}),
    ('Mobiles', 'OnePlus 12R', 'OnePlus', '128GB | Snapdragon 8 Gen 2 | 5500mAh', 4.4, '📱',
     'Iron Gray,Cool Blue', '128GB,256GB', {P: 39499, C: 40200, CM: 39999, IM: 40500}),
    ('Mobiles', 'Redmi Note 13 Pro', 'Xiaomi', '128GB | 200MP camera | AMOLED', 4.2, '📱',
     'Midnight Black,Aurora Purple,Coral Purple', '128GB,256GB', {P: 24499, C: 25200, CM: 24999, IM: 25000}),
    ('Laptops', 'HP Pavilion 15', 'HP', 'Core i5 | 16GB RAM | 512GB SSD', 4.3, '💻',
     'Silver,Space Blue', '256GB SSD,512GB SSD,1TB SSD', {P: 58990, C: 59990, CM: 59490, IM: 60500}),
    ('Laptops', 'Lenovo IdeaPad Slim 3', 'Lenovo', 'Ryzen 5 | 8GB RAM | 512GB SSD', 4.1, '💻',
     'Arctic Grey,Abyss Blue', '256GB SSD,512GB SSD', {P: 41990, C: 42990, CM: 42490, IM: 43200}),
    ('Earphones', 'Apple AirPods Pro 2', 'Apple', 'Noise cancellation | USB-C', 4.8, '🎧',
     'White', '', {P: 24500, C: 25400, CM: 24900, IM: 25100}),
    ('Earphones', 'boAt Rockerz 450', 'boAt', 'Bluetooth | 15 hr battery', 4.1, '🎧',
     'Black,Red,Blue', '', {P: 1399, C: 1599, CM: 1499, IM: 1449}),
    ('Smartwatches', 'Noise ColorFit Pro', 'Noise', '1.8 inch display | 7 day battery', 4.0, '⌚',
     'Black,Silver,Rose Pink', '', {P: 2799, C: 3199, CM: 2999, IM: 2899}),
    ('Smartwatches', 'Apple Watch SE', 'Apple', 'GPS | 40mm | Retina display', 4.6, '⌚',
     'Midnight,Starlight,Silver', '40mm,44mm', {P: 24900, C: 25900, CM: 25490, IM: 25700}),
    ('Power Banks', 'Mi Power Bank 20000mAh', 'Xiaomi', 'Fast charging | Dual USB', 4.3, '🔋',
     'Black,Silver', '10000mAh,20000mAh', {P: 2099, C: 2299, CM: 2199, IM: 2149}),
    ('Power Banks', 'Realme 10000mAh', 'Realme', '18W fast charge | Slim', 4.0, '🔋',
     'Yellow,Black', '', {P: 1099, C: 1199, CM: 1149, IM: 1129}),
    ('TVs', 'Samsung 43 inch 4K Smart TV', 'Samsung', '4K UHD | Smart TV | 60Hz', 4.4, '📺',
     'Black', '32 inch,43 inch,50 inch', {P: 28990, C: 29990, CM: 29490, IM: 30200}),
    ('TVs', 'Mi 32 inch HD Smart TV', 'Xiaomi', 'HD Ready | Android TV', 4.2, '📺',
     'Black', '32 inch,43 inch', {P: 13490, C: 13999, CM: 13790, IM: 14100}),
    ('Speakers', 'JBL Flip 6', 'JBL', 'Bluetooth | Waterproof | 12 hr', 4.6, '🔊',
     'Black,Blue,Red,Teal', '', {P: 9999, C: 10499, CM: 10190, IM: 10300}),
    ('Speakers', 'boAt Stone 352', 'boAt', 'Bluetooth | 10W | 12 hr', 4.0, '🔊',
     'Black,Blue', '', {P: 1299, C: 1499, CM: 1399, IM: 1349}),
]

# RAM for the 6 older products that have a RAM value but no ram field yet
RAM_FIX = {
    'iPhone 15': '6GB',
    'Samsung Galaxy S24': '8GB',
    'OnePlus 12R': '8GB,16GB',
    'Redmi Note 13 Pro': '8GB,12GB',
    'HP Pavilion 15': '16GB',
    'Lenovo IdeaPad Slim 3': '8GB',
}


def placeholder(name, view, bg, fg):
    text = quote_plus(f'{name} {view}')
    return f'https://placehold.co/600x600/{bg}/{fg}.png?text={text}'


def load_data():
    for cat, name, brand, specs, rating, emoji, colors, storages, prices in DATA:
        p = Product.objects.create(
            name=name, brand=brand, category=cat, specs=specs, rating=rating,
            emoji=emoji, colors=colors, storages=storages,
            ram=RAM_FIX.get(name, ''),
            image_url=placeholder(name, 'front', 'e3f2fd', '2874f0'))
        ProductImage.objects.create(product=p, url=placeholder(name, 'back', 'fce4ec', 'c2185b'))
        ProductImage.objects.create(product=p, url=placeholder(name, 'side', 'e8f5e9', '2e7d32'))
        for shop, price in prices.items():
            ShopPrice.objects.create(product=p, shop=shop, price=price)


# category, name, brand, specs, rating, emoji, colors, ram, storages, base price
MORE = [
    ('Mobiles', 'iPhone 15 Pro', 'Apple', 'A17 Pro | 48MP | Titanium', 4.8, '📱', 'Natural,Blue,Black', '8GB', '128GB,256GB,512GB', 119900),
    ('Mobiles', 'Samsung Galaxy S23 FE', 'Samsung', 'Exynos 2200 | 50MP', 4.4, '📱', 'Mint,Cream,Graphite', '8GB', '128GB,256GB', 49999),
    ('Mobiles', 'Samsung Galaxy A55', 'Samsung', 'Exynos 1480 | 50MP | AMOLED', 4.3, '📱', 'Navy,Lilac', '8GB,12GB', '128GB,256GB', 39999),
    ('Mobiles', 'OnePlus Nord CE4', 'OnePlus', 'Snapdragon 7 Gen 3 | 100W', 4.3, '📱', 'Dark Chrome,Celadon', '8GB', '128GB,256GB', 24999),
    ('Mobiles', 'Realme 12 Pro+', 'Realme', 'Periscope camera | 67W', 4.3, '📱', 'Navigator Beige,Submarine Blue', '8GB,12GB', '128GB,256GB', 29999),
    ('Mobiles', 'Vivo V30', 'Vivo', '50MP selfie | 80W', 4.2, '📱', 'Andaman Blue,Peacock Green', '8GB,12GB', '128GB,256GB', 33999),
    ('Mobiles', 'Oppo Reno 11', 'Oppo', '50MP portrait | 67W', 4.2, '📱', 'Wave Green,Rock Grey', '8GB', '128GB,256GB', 29999),
    ('Mobiles', 'Google Pixel 8', 'Google', 'Tensor G3 | 50MP', 4.5, '📱', 'Obsidian,Hazel,Rose', '8GB', '128GB,256GB', 58999),
    ('Mobiles', 'Nothing Phone 2a', 'Nothing', 'Glyph | Dimensity 7200', 4.3, '📱', 'Black,White', '8GB,12GB', '128GB,256GB', 23999),
    ('Mobiles', 'Poco X6 Pro', 'Xiaomi', 'Dimensity 8300 | 64MP', 4.2, '📱', 'Black,Yellow,Grey', '8GB,12GB', '256GB,512GB', 26999),
    ('Mobiles', 'Motorola Edge 50 Fusion', 'Motorola', 'pOLED | 68W', 4.2, '📱', 'Forest Blue,Hot Pink', '8GB,12GB', '128GB,256GB', 22999),
    ('Mobiles', 'iQOO Neo 9 Pro', 'iQOO', 'Snapdragon 8 Gen 2 | 120W', 4.4, '📱', 'Fiery Red,Conqueror Black', '8GB,12GB', '128GB,256GB', 35999),
    ('Laptops', 'MacBook Air M2', 'Apple', 'M2 | 13.6 inch | 18hr battery', 4.8, '💻', 'Midnight,Starlight,Silver', '8GB,16GB', '256GB SSD,512GB SSD', 99900),
    ('Laptops', 'Dell Inspiron 15', 'Dell', 'Core i5 | FHD | Backlit', 4.1, '💻', 'Silver,Black', '8GB,16GB', '512GB SSD,1TB SSD', 52990),
    ('Laptops', 'ASUS Vivobook 15', 'ASUS', 'Ryzen 7 | OLED', 4.2, '💻', 'Quiet Blue,Indie Black', '8GB,16GB', '512GB SSD,1TB SSD', 49990),
    ('Laptops', 'Acer Nitro V', 'Acer', 'Core i5 | RTX 4050 | 144Hz', 4.3, '💻', 'Black', '16GB', '512GB SSD,1TB SSD', 74990),
    ('Earphones', 'Sony WH-1000XM5', 'Sony', 'ANC | 30hr battery', 4.7, '🎧', 'Black,Silver', '', '', 29990),
    ('Earphones', 'OnePlus Buds 3', 'OnePlus', 'ANC | 44hr battery', 4.3, '🎧', 'Splendid Blue,Metallic Gray', '', '', 5499),
    ('Earphones', 'Samsung Galaxy Buds2 Pro', 'Samsung', 'ANC | Hi-Fi audio', 4.4, '🎧', 'Graphite,White', '', '', 12999),
    ('Smartwatches', 'Samsung Galaxy Watch 6', 'Samsung', 'AMOLED | Health sensors', 4.4, '⌚', 'Graphite,Silver', '', '40mm,44mm', 24999),
    ('Smartwatches', 'boAt Wave Call 2', 'boAt', 'Bluetooth calling | 1.83 inch', 4.0, '⌚', 'Black,Blue', '', '', 1999),
    ('Smartwatches', 'Fire-Boltt Ninja', 'Fire-Boltt', '1.69 inch | SpO2', 3.9, '⌚', 'Black,Pink', '', '', 1299),
    ('Power Banks', 'Anker PowerCore 20000', 'Anker', '22.5W | PD', 4.5, '🔋', 'Black', '', '10000mAh,20000mAh', 3299),
    ('Power Banks', 'Ambrane 10000mAh', 'Ambrane', '20W fast charge', 4.1, '🔋', 'Black,Blue', '', '', 1199),
    ('TVs', 'LG 43 inch 4K Smart TV', 'LG', 'webOS | 4K UHD', 4.4, '📺', 'Black', '', '43 inch,50 inch,55 inch', 32990),
    ('TVs', 'Sony Bravia 55 inch 4K', 'Sony', 'Google TV | Dolby Vision', 4.6, '📺', 'Black', '', '43 inch,55 inch,65 inch', 64990),
    ('TVs', 'OnePlus Y1S 43 inch', 'OnePlus', 'Android TV | 4K', 4.2, '📺', 'Black', '', '32 inch,43 inch', 24999),
    ('Speakers', 'Sony SRS-XB13', 'Sony', 'Extra Bass | IP67', 4.3, '🔊', 'Black,Blue,Pink', '', '', 3990),
    ('Speakers', 'Marshall Emberton II', 'Marshall', '30hr | IP67', 4.6, '🔊', 'Black,Cream', '', '', 13999),
    ('Speakers', 'Bose SoundLink Flex', 'Bose', 'Waterproof | 12hr', 4.6, '🔊', 'Black,Stone Blue', '', '', 12999),
]

# 70 more gadgets
MORE2 = [
    # Mobiles
    ('Mobiles', 'Redmi Note 13 5G', 'Xiaomi', '108MP | AMOLED | 33W', 4.2, '📱', 'Arctic White,Prism Gold,Stealth Black', '6GB,8GB', '128GB,256GB', 17999),
    ('Mobiles', 'Redmi Note 13 Pro+', 'Xiaomi', '200MP | 120W | Curved AMOLED', 4.4, '📱', 'Fusion Black,Fusion Purple,Fusion White', '8GB,12GB', '256GB,512GB', 29999),
    ('Mobiles', 'Redmi 13C', 'Xiaomi', '50MP | 90Hz | 5000mAh', 4.0, '📱', 'Starlight Black,Starshine Green', '4GB,6GB', '128GB,256GB', 9999),
    ('Mobiles', 'Redmi 12 5G', 'Xiaomi', 'Snapdragon 4 Gen 2 | 50MP', 4.1, '📱', 'Jade Black,Pastel Blue', '6GB,8GB', '128GB,256GB', 11999),
    ('Mobiles', 'Poco M6 Pro', 'Xiaomi', 'Snapdragon 4 Gen 2 | 90Hz', 4.1, '📱', 'Power Black,Forest Green', '6GB,8GB', '128GB,256GB', 11999),
    ('Mobiles', 'Poco F6', 'Xiaomi', 'Snapdragon 8s Gen 3 | 90W', 4.4, '📱', 'Titanium,Green', '8GB,12GB', '256GB,512GB', 29999),
    ('Mobiles', 'Samsung Galaxy M35', 'Samsung', '6000mAh | AMOLED | 50MP', 4.2, '📱', 'Moonlight Blue,Daybreak Blue,Thunder Grey', '6GB,8GB', '128GB,256GB', 16999),
    ('Mobiles', 'Samsung Galaxy A15 5G', 'Samsung', 'Super AMOLED | 50MP', 4.0, '📱', 'Blue Black,Light Blue', '6GB,8GB', '128GB,256GB', 14999),
    ('Mobiles', 'Samsung Galaxy F15 5G', 'Samsung', '6000mAh | 90Hz AMOLED', 4.0, '📱', 'Jazzy Green,Groovy Violet', '4GB,6GB', '128GB', 12999),
    ('Mobiles', 'Samsung Galaxy S24 Ultra', 'Samsung', 'Snapdragon 8 Gen 3 | 200MP | S Pen', 4.8, '📱', 'Titanium Black,Titanium Gray,Titanium Violet', '12GB', '256GB,512GB,1TB', 129999),
    ('Mobiles', 'iPhone 14', 'Apple', 'A15 Bionic | 12MP dual camera', 4.6, '📱', 'Midnight,Purple,Starlight', '6GB', '128GB,256GB,512GB', 59900),
    ('Mobiles', 'iPhone 13', 'Apple', 'A15 Bionic | Super Retina XDR', 4.6, '📱', 'Pink,Blue,Midnight', '4GB', '128GB,256GB', 49900),
    ('Mobiles', 'iPhone 15 Plus', 'Apple', 'A16 Bionic | 6.7 inch | 48MP', 4.6, '📱', 'Black,Blue,Green,Yellow', '6GB', '128GB,256GB,512GB', 79900),
    ('Mobiles', 'iPhone 15 Pro Max', 'Apple', 'A17 Pro | 5x Telephoto | Titanium', 4.8, '📱', 'Natural Titanium,Blue Titanium,Black Titanium', '8GB', '256GB,512GB,1TB', 159900),
    ('Mobiles', 'OnePlus 12', 'OnePlus', 'Snapdragon 8 Gen 3 | Hasselblad | 100W', 4.6, '📱', 'Silky Black,Flowy Emerald', '12GB,16GB', '256GB,512GB', 64999),
    ('Mobiles', 'OnePlus 11R', 'OnePlus', 'Snapdragon 8+ Gen 1 | 100W', 4.3, '📱', 'Sonic Black,Galactic Silver', '8GB,16GB', '128GB,256GB', 39999),
    ('Mobiles', 'OnePlus Nord 4', 'OnePlus', 'Metal unibody | Snapdragon 7+ Gen 3', 4.4, '📱', 'Mercurial Silver,Obsidian Midnight', '8GB,12GB', '128GB,256GB', 29999),
    ('Mobiles', 'Realme Narzo 70 Pro', 'Realme', 'Sony IMX890 | 67W', 4.2, '📱', 'Glass Gold,Glass Green', '8GB', '128GB,256GB', 19999),
    ('Mobiles', 'Realme 12x 5G', 'Realme', 'Dimensity 6100+ | 45W', 4.0, '📱', 'Twilight Purple,Woodland Green', '6GB,8GB', '128GB,256GB', 13999),
    ('Mobiles', 'Realme P1 5G', 'Realme', 'AMOLED | 45W | 5000mAh', 4.1, '📱', 'Peacock Green,Phoenix Red', '6GB,8GB', '128GB,256GB', 15999),
    ('Mobiles', 'Vivo T3 5G', 'Vivo', 'Dimensity 7200 | AMOLED', 4.2, '📱', 'Cosmic Blue,Crystal Flake', '8GB', '128GB,256GB', 19999),
    ('Mobiles', 'Vivo Y28 5G', 'Vivo', 'Dimensity 6020 | 5000mAh', 4.0, '📱', 'Glitter Aqua,Crystal Purple', '4GB,6GB', '128GB', 14999),
    ('Mobiles', 'Vivo X100', 'Vivo', 'Dimensity 9300 | Zeiss | 120W', 4.6, '📱', 'Asteroid Black,Stargaze Blue', '12GB,16GB', '256GB,512GB', 63999),
    ('Mobiles', 'Oppo F25 Pro 5G', 'Oppo', 'Dimensity 7050 | 64MP | 67W', 4.2, '📱', 'Lava Red,Ocean Blue', '8GB', '128GB,256GB', 24999),
    ('Mobiles', 'Oppo A78 5G', 'Oppo', '90Hz | 33W | 5000mAh', 4.0, '📱', 'Glowing Black,Glowing Blue', '8GB', '128GB,256GB', 17999),
    ('Mobiles', 'Motorola G84 5G', 'Motorola', 'pOLED 120Hz | 50MP OIS', 4.2, '📱', 'Marshmallow Blue,Viva Magenta', '8GB', '128GB,256GB', 17999),
    ('Mobiles', 'Motorola G54 5G', 'Motorola', 'Dimensity 7020 | 6000mAh', 4.1, '📱', 'Midnight Blue,Pearl Blue', '8GB', '128GB,256GB', 15999),
    ('Mobiles', 'Nothing Phone 2', 'Nothing', 'Snapdragon 8+ Gen 1 | Glyph', 4.4, '📱', 'Dark Grey,White', '8GB,12GB', '128GB,256GB', 39999),
    ('Mobiles', 'CMF Phone 1', 'Nothing', 'Dimensity 7300 | Swappable back', 4.2, '📱', 'Black,Blue,Orange', '6GB,8GB', '128GB,256GB', 15999),
    ('Mobiles', 'Google Pixel 8 Pro', 'Google', 'Tensor G3 | 50MP | 7 yr updates', 4.6, '📱', 'Obsidian,Porcelain,Bay', '12GB', '128GB,256GB,512GB', 98999),
    ('Mobiles', 'Google Pixel 7a', 'Google', 'Tensor G2 | 64MP', 4.4, '📱', 'Charcoal,Sea,Snow', '8GB', '128GB', 43999),
    ('Mobiles', 'iQOO Z9 5G', 'iQOO', 'Dimensity 7200 | 44W', 4.2, '📱', 'Brushed Green,Graphene Blue', '8GB', '128GB,256GB', 19999),
    ('Mobiles', 'Infinix Note 40 Pro', 'Infinix', '108MP | 100W | AMOLED', 4.1, '📱', 'Titan Gold,Vintage Green', '8GB', '256GB', 21999),
    ('Mobiles', 'Tecno Camon 30', 'Tecno', '50MP OIS | AMOLED', 4.0, '📱', 'Basalt Dark,Haze Silver', '8GB', '256GB', 21999),
    ('Mobiles', 'Lava Blaze 2 5G', 'Lava', 'Dimensity 6020 | 50MP', 3.9, '📱', 'Glass Blue,Glass Lavender', '4GB,6GB', '128GB', 9999),
    ('Mobiles', 'ASUS ROG Phone 8', 'ASUS', 'Gaming | Snapdragon 8 Gen 3 | 165Hz', 4.5, '📱', 'Phantom Black,Rebel Grey', '12GB,16GB', '256GB,512GB', 94999),
    # Laptops
    ('Laptops', 'HP 15s', 'HP', 'Ryzen 5 | FHD | Thin and light', 4.1, '💻', 'Natural Silver', '8GB,16GB', '512GB SSD,1TB SSD', 42990),
    ('Laptops', 'Lenovo LOQ 15', 'Lenovo', 'Core i5 | RTX 3050 | 144Hz', 4.3, '💻', 'Luna Grey', '8GB,16GB', '512GB SSD,1TB SSD', 69990),
    ('Laptops', 'Dell G15', 'Dell', 'Ryzen 5 | RTX 3050 | 120Hz', 4.2, '💻', 'Dark Shadow Grey', '8GB,16GB', '512GB SSD,1TB SSD', 72990),
    ('Laptops', 'ASUS TUF Gaming F15', 'ASUS', 'Core i5 | RTX 4050 | 144Hz', 4.4, '💻', 'Graphite Black,Mecha Gray', '16GB', '512GB SSD,1TB SSD', 79990),
    ('Laptops', 'MSI Modern 14', 'MSI', 'Core i3 | 14 inch | 1.4 kg', 4.0, '💻', 'Classic Black', '8GB,16GB', '512GB SSD', 34990),
    ('Laptops', 'Acer Aspire 5', 'Acer', 'Core i5 | FHD | Metal body', 4.1, '💻', 'Steel Gray', '8GB,16GB', '512GB SSD,1TB SSD', 46990),
    ('Laptops', 'MacBook Pro 14 M3', 'Apple', 'M3 | Liquid Retina XDR | 22hr', 4.8, '💻', 'Space Gray,Silver', '8GB,16GB,24GB', '512GB SSD,1TB SSD', 169900),
    ('Laptops', 'MacBook Air M1', 'Apple', 'M1 | 13.3 inch | Fanless', 4.7, '💻', 'Space Gray,Gold,Silver', '8GB', '256GB SSD,512GB SSD', 69900),
    ('Laptops', 'HP Victus 15', 'HP', 'Ryzen 5 | RTX 3050 | 144Hz', 4.2, '💻', 'Mica Silver,Performance Blue', '8GB,16GB', '512GB SSD,1TB SSD', 64990),
    ('Laptops', 'Lenovo ThinkPad E14', 'Lenovo', 'Core i5 | Business | Fingerprint', 4.2, '💻', 'Graphite Black', '8GB,16GB', '512GB SSD,1TB SSD', 61990),
    ('Laptops', 'Samsung Galaxy Book4', 'Samsung', 'Core i5 | AMOLED touch', 4.1, '💻', 'Gray,Silver', '8GB,16GB', '512GB SSD', 56990),
    # Earphones
    ('Earphones', 'Apple AirPods 3rd Gen', 'Apple', 'Spatial audio | MagSafe case', 4.6, '🎧', 'White', '', '', 17900),
    ('Earphones', 'boAt Airdopes 141', 'boAt', '42hr playback | ENx noise cancel', 4.0, '🎧', 'Bold Black,Bold Blue,Bold White', '', '', 1299),
    ('Earphones', 'Realme Buds T300', 'Realme', '30dB ANC | 40hr', 4.2, '🎧', 'Youth White,Stylish Black', '', '', 2299),
    ('Earphones', 'Nothing Ear 2', 'Nothing', 'Hi-Res | ANC | Dual connection', 4.4, '🎧', 'White,Black', '', '', 9999),
    ('Earphones', 'JBL Tune 230NC', 'JBL', 'ANC | 40hr | Pure Bass', 4.2, '🎧', 'Black,White,Blue', '', '', 4999),
    ('Earphones', 'Sony WF-C700N', 'Sony', 'ANC | 15hr | IPX4', 4.3, '🎧', 'Black,White,Lavender', '', '', 7990),
    ('Earphones', 'Bose QuietComfort 45', 'Bose', 'World class ANC | 24hr', 4.7, '🎧', 'Black,White Smoke', '', '', 24900),
    ('Earphones', 'Noise Buds VS104', 'Noise', '45hr playtime | Quad mic ENC', 3.9, '🎧', 'Jet Black,Snow White', '', '', 1099),
    # Smartwatches
    ('Smartwatches', 'Apple Watch Series 9', 'Apple', 'S9 chip | Double tap | Always-on', 4.7, '⌚', 'Midnight,Starlight,Pink', '', '41mm,45mm', 41900),
    ('Smartwatches', 'Apple Watch Ultra 2', 'Apple', 'Titanium | 36hr | Dual GPS', 4.8, '⌚', 'Titanium', '', '49mm', 89900),
    ('Smartwatches', 'Samsung Galaxy Fit3', 'Samsung', 'AMOLED | 13 day battery', 4.1, '⌚', 'Gray,Silver,Pink Gold', '', '', 4999),
    ('Smartwatches', 'Noise Pulse 2 Max', 'Noise', '1.85 inch | BT calling', 4.0, '⌚', 'Jet Black,Classic Silver', '', '', 1799),
    ('Smartwatches', 'Fastrack Reflex Vox 2', 'Fastrack', 'Alexa | 1.83 inch', 4.0, '⌚', 'Black,Teal,Pink', '', '', 2499),
    ('Smartwatches', 'Amazfit GTS 4 Mini', 'Amazfit', 'AMOLED | 15 day battery', 4.2, '⌚', 'Midnight Black,Flamingo Pink', '', '', 7999),
    ('Smartwatches', 'OnePlus Watch 2', 'OnePlus', 'Dual-engine | 100hr | Wear OS', 4.4, '⌚', 'Black Steel,Radiant Steel', '', '', 24999),
    ('Smartwatches', 'Fire-Boltt Phoenix', 'Fire-Boltt', '1.39 inch | BT calling', 3.9, '⌚', 'Black,Gold,Silver', '', '', 1999),
    # Power Banks
    ('Power Banks', 'Mi 33W Power Bank 10000mAh', 'Xiaomi', '33W | Triple output', 4.2, '🔋', 'Black', '', '', 2999),
    ('Power Banks', 'Realme 20000mAh 30W', 'Realme', '30W dart | Dual USB', 4.2, '🔋', 'Black,Yellow', '', '', 2599),
    ('Power Banks', 'Portronics Luxcell 10000', 'Portronics', '22.5W | Digital display', 4.0, '🔋', 'Black,Blue', '', '', 1099),
    ('Power Banks', 'Ambrane 20000mAh', 'Ambrane', '22.5W | Type-C PD', 4.1, '🔋', 'Black,Grey', '', '', 2299),
    ('Power Banks', 'Syska 10000mAh', 'Syska', '12W | Compact', 3.9, '🔋', 'Black,Blue,Red', '', '', 899),
    ('Power Banks', 'Samsung 10000mAh 25W', 'Samsung', '25W Super fast | USB-C', 4.4, '🔋', 'Black,Silver', '', '', 1799),
    # TVs
    ('TVs', 'Redmi Smart TV 43 inch 4K', 'Xiaomi', 'Fire TV | Dolby Vision', 4.2, '📺', 'Black', '', '32 inch,43 inch,50 inch', 24999),
    ('TVs', 'TCL 55 inch 4K QLED', 'TCL', 'QLED | Google TV | Dolby Audio', 4.3, '📺', 'Black', '', '43 inch,50 inch,55 inch,65 inch', 38990),
    ('TVs', 'Vu 50 inch 4K Smart TV', 'Vu', 'Google TV | 50W sound', 4.2, '📺', 'Black', '', '43 inch,50 inch,55 inch', 27999),
    ('TVs', 'Samsung 55 inch Crystal 4K', 'Samsung', 'Crystal 4K | Tizen | 60Hz', 4.4, '📺', 'Black', '', '43 inch,50 inch,55 inch,65 inch', 47990),
    ('TVs', 'LG 55 inch OLED evo C3', 'LG', 'OLED | 120Hz | Dolby Atmos', 4.8, '📺', 'Black', '', '55 inch,65 inch', 119990),
    ('TVs', 'Sony Bravia 43 inch Full HD', 'Sony', 'Full HD | Google TV | X-Reality', 4.4, '📺', 'Black', '', '32 inch,43 inch', 41990),
    # Speakers
    ('Speakers', 'JBL Charge 5', 'JBL', 'IP67 | 20hr | Powerbank', 4.7, '🔊', 'Black,Blue,Red,Squad', '', '', 15999),
    ('Speakers', 'JBL Go 3', 'JBL', 'IP67 | Pocket size | 5hr', 4.4, '🔊', 'Black,Blue,Pink,Orange', '', '', 2299),
    ('Speakers', 'boAt Stone 1000', 'boAt', '14W | 8hr | IPX4', 4.0, '🔊', 'Black,Blue', '', '', 3499),
    ('Speakers', 'Sony SRS-XB100', 'Sony', 'IP67 | 16hr | Extra Bass', 4.4, '🔊', 'Black,Blue,Orange', '', '', 4990),
    ('Speakers', 'Amazon Echo Dot 5th Gen', 'Amazon', 'Alexa | Smart speaker', 4.3, '🔊', 'Charcoal,Glacier White,Deep Sea Blue', '', '', 5499),
    ('Speakers', 'Zebronics Zeb-Juke', 'Zebronics', '40W | Karaoke mic | RGB', 3.9, '🔊', 'Black,Red', '', '', 1499),
]

ALL_MORE = MORE + MORE2


def _h(*parts):
    return int(hashlib.md5('|'.join(parts).encode()).hexdigest(), 16)


def store_price(base, name, shop, variant=''):
    """Price of one product in one store. Each store gets its own jitter between
    -5% and +5%, so a different store is cheapest for different products
    (and for different storage variants of the same product)."""
    jitter = ((_h(name, variant, shop) % 1001) - 500) / 10000.0
    return int(round(base * (1 + jitter) / 10.0) * 10)


def _make_prices(p, base):
    variants = p.storage_list() or ['Standard']
    first = variants[0]
    for shop in SHOPS:
        ShopPrice.objects.create(product=p, shop=shop, price=store_price(base, p.name, shop, first))
    for i, v in enumerate(variants):
        tier = base * (1 + 0.12 * i)
        for shop in SHOPS:
            VariantPrice.objects.create(
                product=p, shop=shop, variant=v,
                price=store_price(tier, p.name, shop, v))


def load_more():
    """Add every gadget in ALL_MORE that is not already in the database."""
    added = 0
    for cat, name, brand, specs, rating, emoji, colors, ram, storages, base in ALL_MORE:
        if Product.objects.filter(name=name).exists():
            continue
        p = Product.objects.create(
            name=name, brand=brand, category=cat, specs=specs, rating=rating,
            emoji=emoji, colors=colors, ram=ram, storages=storages,
            image_url=placeholder(name, 'front', 'e3f2fd', '2874f0'))
        _make_prices(p, base)
        added += 1
    return added


def fix_ram():
    """Fill the RAM of the 6 original products."""
    for name, ram in RAM_FIX.items():
        Product.objects.filter(name=name, ram='').update(ram=ram)


def reprice_all(names=None):
    """Give products different prices in each store, so the best store changes.
    Run this ONE time on the old products. ShopPrice rows are updated in place,
    so items already in carts keep working."""
    qs = Product.objects.all()
    if names is not None:
        qs = qs.filter(name__in=names)
    for p in qs:
        sps = list(p.prices.all())
        if not sps:
            continue
        base = sum(s.price for s in sps) / len(sps)
        variants = p.storage_list() or ['Standard']
        for sp in sps:
            sp.price = store_price(base, p.name, sp.shop, variants[0])
            sp.save()
        p.variant_prices.all().delete()
        for i, v in enumerate(variants):
            tier = base * (1 + 0.12 * i)
            for sp in sps:
                VariantPrice.objects.create(
                    product=p, shop=sp.shop, variant=v,
                    price=store_price(tier, p.name, sp.shop, v))