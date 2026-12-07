# Image credits

The demo product photos in `static/seed_images/` come from
[Pexels](https://www.pexels.com/) and are used under the
[Pexels License](https://www.pexels.com/license/): free to use, including commercially,
no attribution required (credited here anyway). The photos are not an endorsement by the
photographers or by Pexels.

Each file was cropped to 4:3 (800×600) and re-encoded as JPEG. No other edits.
`python manage.py seed_demo` copies them into `media/products_images/`.

| File | Product | Source (photo page) | Licence |
| --- | --- | --- | --- |
| `earbuds.jpg` | سماعة بلوتوث لاسلكية | https://www.pexels.com/photo/photo-of-mivi-wireless-earphones-14915233/ | Pexels License |
| `charger.jpg` | شاحن سريع 25 واط | https://www.pexels.com/photo/white-and-black-adapter-on-white-surface-3921710/ | Pexels License |
| `powerbank.jpg` | باور بانك 10000 مللي أمبير | https://www.pexels.com/photo/a-smartphone-charging-with-a-power-bank-14706040/ | Pexels License |
| `tshirt.jpg` | تيشيرت قطن أوفر سايز | https://www.pexels.com/photo/young-man-in-white-t-shirt-smiling-13977817/ | Pexels License |
| `jeans.jpg` | بنطلون جينز كلاسيك | https://www.pexels.com/photo/photo-of-denim-jeans-with-buttons-13976002/ | Pexels License |
| `jacket.jpg` | جاكيت خفيف للموسم | https://www.pexels.com/photo/man-in-a-valley-in-summer-18838617/ | Pexels License |
| `glasses.jpg` | طقم أكواب زجاج 6 قطع | https://www.pexels.com/photo/colorful-drinking-glasses-on-blue-surface-11103386/ | Pexels License |
| `pan.jpg` | مقلاة غير لاصقة 26 سم | https://www.pexels.com/photo/sauteed-tomatoes-and-onions-in-skillet-37342084/ | Pexels License |
| `yogamat.jpg` | سجادة يوجا مانعة للانزلاق | https://www.pexels.com/photo/close-up-photo-of-a-rolled-yoga-mat-4028197/ | Pexels License |
| `dumbbell.jpg` | دمبل قابل للتعديل 10 كجم | https://www.pexels.com/photo/steell-gym-equipments-3999606/ | Pexels License |

Fonts: IBM Plex Sans Arabic via Google Fonts, SIL Open Font License 1.1.

To use your own photos: replace the file in `static/seed_images/` with the same name, or
upload an image for a product from the admin (`/admin/products/product/`). The grid falls
back to a letter tile for any product without a photo.
