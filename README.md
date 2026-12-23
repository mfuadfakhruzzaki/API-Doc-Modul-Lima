# Modul Lima — API resep

Dokumentasi saja, tanpa implementasi server atau persyaratan hosting. [OpenAPI 3.1](openapi.yaml) adalah transkripsi kontrak, bukan hasil pengujian server. Contoh menggunakan data fiktif; tidak ada request yang dijalankan oleh validator.

[Resep](#recipes) · [Ulasan](#reviews) · [Favorit](#favorites) · [Unggah](#upload) · [Validasi offline](#validasi-offline)

## Cara membaca kontrak

```mermaid
flowchart LR
  M[Contoh Markdown] --> V[Validator offline]
  O[OpenAPI 3.1] --> V
  O --> L[Redocly lint]
  V --> C[GitHub Actions]
  L --> C
```

Mulai dari [contoh resep](#recipes) untuk request dan respons. Gunakan [spesifikasi](openapi.yaml) untuk tipe, enum, format UUID, dan field wajib. Diagram menjelaskan pipeline dokumentasi, bukan topologi server.

## Cakupan dan asumsi

13 operasi pada 7 path. `id` dan `recipe_id` di path wajib; keduanya UUID berdasarkan contoh lama. Format path menggunakan `{id}` seperti OpenAPI. `user_identifier` adalah parameter aplikasi, bukan bukti autentikasi. Header autentikasi, batas pagination, satuan waktu persiapan, serta kode HTTP persis belum dikonfirmasi. Contoh sukses dikelompokkan sebagai `2XX` dan kegagalan sebagai `4XX`/`default` di spesifikasi; 400 untuk input salah dan 404 untuk ID tidak ditemukan hanya ilustrasi. Jangan mengasumsikan body DELETE selalu tersedia. `security: []` hanya menggambarkan contoh tanpa kredensial; autentikasi server **tidak diketahui**. Sumber tidak mencantumkan lisensi; peringatan lint `info-license` sengaja dilaporkan, bukan diabaikan oleh konfigurasi.

| Kelompok | Metode dan path relatif terhadap `/api/v1` | Input wajib |
|---|---|---|
| Recipes | GET, POST `/recipes`; GET, PUT, PATCH, DELETE `/recipes/{id}` | POST: name, category, ingredients, steps. PUT: seluruh field contoh POST. PATCH: satu atau lebih field. |
| Reviews | GET, POST `/recipes/{recipe_id}/reviews`; PUT, DELETE `/reviews/{id}` | POST: user_identifier, rating. PUT: rating. |
| Favorites | GET `/favorites`; POST `/favorites/toggle` | Query user_identifier; toggle: recipe_id dan user_identifier. |
| Upload | POST `/upload` | Multipart image, maksimum 5 MB. |

## Validasi offline

Python 3.12 (virtual environment baru) dan Node.js 22+ untuk lint. Instalasi paket membutuhkan jaringan; validasi tidak mengirim request ke server resep:

```sh
python -m pip install -r requirements.txt
python -I validate.py
npx --yes @redocly/cli@2.11.1 lint openapi.yaml
```

Validator memeriksa semua contoh JSON, bentuk request/response, rute dan parameter tanpa mengakses API. Hasil normal: `16 JSON examples; 13 operations; 7 paths; OpenAPI valid`.


### Troubleshooting

- `duplicate scalar query parameter`: sertakan satu nilai per parameter, bukan beberapa `page` atau `limit`.
- `ValidationError`: periksa tipe, UUID, field wajib, dan apakah contoh adalah body input atau envelope respons. Jalankan kembali validator sesudah mengubah Markdown **dan** OpenAPI.
- Validator tidak memerlukan URL layanan, API key, atau data pengguna. Domain `.invalid` tidak dapat digunakan untuk request nyata.

## Base URL
`https://api.example.invalid` (placeholder; gunakan hanya alamat yang telah dikonfirmasi pemilik API).

## Response format

### Success Response:

```json
{
  "success": true,
  "message": "Operation successful",
  "data": {"id": "00000000-0000-4000-8000-000000000001"}
}
```

### Error Response:

```json
{
  "success": false,
  "message": "Invalid input",
  "error": "rating must be between 1 and 5"
}
```

### Paginated Response:

```json
{
  "success": true,
  "data": [],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 0,
    "total_pages": 0
  }
}
```

## Recipes

### `GET /api/v1/recipes`

Get all recipes dengan pagination, search, dan filter. Parameter berikut opsional. Bentuk response mengikuti contoh paginated di atas; nilai total_pages saat kosong bersifat ilustratif.

**Query Parameters:**

- `page` (int) - Page number (default: 1)
- `limit` (int) - Items per page (default: 10)
- `category` (string) - Filter by category: `makanan` | `minuman`
- `difficulty` (string) - Filter by difficulty: `mudah` | `sedang` | `sulit`
- `search` (string) - Search in name/description
- `sort_by` (string) - Sort by field (default: `created_at`)
- `order` (string) - Sort order: `asc` | `desc` (default: `desc`)

**Example:**

```http
GET /api/v1/recipes?category=makanan&difficulty=mudah&page=1&limit=10
```

### `GET /api/v1/recipes/{id}`

Get recipe by ID.

**Response:**

```json
{
  "success": true,
  "message": "Recipe retrieved successfully",
  "data": {
    "id": "00000000-0000-4000-8000-000000000001",
    "name": "Nasi Goreng",
    "category": "makanan",
    "description": "Nasi goreng dengan telur",
    "image_url": "https://cdn.example.invalid/xxx.jpg",
    "prep_time": 15,
    "cook_time": 20,
    "servings": 4,
    "difficulty": "mudah",
    "is_featured": true,
    "average_rating": 4.5,
    "review_count": 10,
    "ingredients": [
      {
        "id": "00000000-0000-4000-8000-000000000002",
        "name": "Nasi putih",
        "quantity": "500 gram"
      }
    ],
    "steps": [
      {
        "id": "00000000-0000-4000-8000-000000000003",
        "step_number": 1,
        "instruction": "Panaskan minyak..."
      }
    ],
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
}
```

### `POST /api/v1/recipes`

Create new recipe.

**Request Body:**

```json
{
  "name": "Nasi Goreng Spesial",
  "category": "makanan",
  "description": "Nasi goreng dengan bumbu khas nusantara",
  "image_url": "https://cdn.example.invalid/xxx.jpg",
  "prep_time": 15,
  "cook_time": 20,
  "servings": 4,
  "difficulty": "mudah",
  "is_featured": false,
  "ingredients": [
    {
      "name": "Nasi putih",
      "quantity": "500 gram"
    }
  ],
  "steps": ["Panaskan minyak di wajan", "Tumis bumbu halus hingga harum"]
}
```

**Validation:**

- `name` - required, min 3, max 200 chars
- `category` - required, must be `makanan` or `minuman`
- `ingredients` - required, min 1 item
- `steps` - required, min 1 item

### `PUT /api/v1/recipes/{id}`

Update existing recipe (full replacement). Use the POST example with all fields present. This stricter PUT requirement follows the original full-replacement note and remains unverified.

**Note:** This replaces the entire recipe including all ingredients and steps.

### `PATCH /api/v1/recipes/{id}`

Partially update recipe. Send at least one field (assumption). Only send the fields you want to update.

**Request Body Examples:**

Update name only:

```json
{
  "name": "Nasi Goreng Special Updated"
}
```

Update image URL only:

```json
{
  "image_url": "https://cdn.example.invalid/new-image.jpg"
}
```

Update multiple fields:

```json
{
  "name": "Nasi Goreng Special",
  "difficulty": "sedang",
  "prep_time": 20,
  "is_featured": true
}
```

Update ingredients only:

```json
{
  "ingredients": [
    {
      "name": "Nasi putih",
      "quantity": "600 gram"
    },
    {
      "name": "Telur",
      "quantity": "2 butir"
    }
  ]
}
```

**Available Fields:**

- `name` (string, min 3, max 200 chars)
- `category` (string, `makanan` or `minuman`)
- `description` (string)
- `image_url` (string)
- `prep_time` (int, >= 0)
- `cook_time` (int, >= 0)
- `servings` (int, >= 1)
- `difficulty` (string, `mudah`, `sedang`, or `sulit`)
- `is_featured` (boolean)
- `ingredients` (array, min 1 if provided)
- `steps` (array of strings, min 1 if provided)

**Note:**

- Only provided fields will be updated
- If `ingredients` or `steps` are provided, they will completely replace the old ones
- Omitted fields will keep their current values

### `DELETE /api/v1/recipes/{id}`

Delete recipe (cascade delete ingredients, steps, reviews, favorites).

---

## Reviews

### `GET /api/v1/recipes/{recipe_id}/reviews`

Get all reviews for a recipe.

**Response:**

```json
{
  "success": true,
  "message": "Reviews retrieved successfully",
  "data": [
    {
      "id": "00000000-0000-4000-8000-000000000004",
      "recipe_id": "00000000-0000-4000-8000-000000000001",
      "user_identifier": "demo-reader",
      "rating": 5,
      "comment": "Enak banget!",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### `POST /api/v1/recipes/{recipe_id}/reviews`

Create review for a recipe.

**Request Body:**

```json
{
  "user_identifier": "demo-reader",
  "rating": 5,
  "comment": "Resep yang sangat enak dan mudah dibuat!"
}
```

**Validation:**

- `user_identifier` - required, min 1 char
- `rating` - required, must be 1-5
- `comment` - optional, max 500 chars

### `PUT /api/v1/reviews/{id}`

Update existing review.

**Request Body:**

```json
{
  "rating": 4,
  "comment": "Updated review comment"
}
```

**Validation:**

- `rating` - required, must be 1-5
- `comment` - optional, max 500 chars

### `DELETE /api/v1/reviews/{id}`

Delete review.

---

## Favorites

### `GET /api/v1/favorites`

Get all favorite recipes by user identifier.

**Query Parameters:**

- `user_identifier` (string) - required

**Example:**

```http
GET /api/v1/favorites?user_identifier=demo-reader
```

**Response:**

```json
{
  "success": true,
  "message": "Favorites retrieved successfully",
  "data": [
    {
      "id": "00000000-0000-4000-8000-000000000001",
      "name": "Nasi Goreng",
      "category": "makanan",
      "description": "Nasi goreng dengan telur",
      "image_url": "https://cdn.example.invalid/xxx.jpg",
      "prep_time": 15,
      "cook_time": 20,
      "servings": 4,
      "difficulty": "mudah",
      "is_featured": true,
      "average_rating": 4.5,
      "review_count": 10,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### `POST /api/v1/favorites/toggle`

Toggle favorite (add if not exists, remove if exists).

**Request Body:**

```json
{
  "recipe_id": "00000000-0000-4000-8000-000000000001",
  "user_identifier": "demo-reader"
}
```

**Response:**

```json
{
  "success": true,
  "message": "Recipe added to favorites",
  "data": {
    "is_favorited": true
  }
}
```

---

## Upload

### `POST /api/v1/upload`

Upload recipe image. MinIO disebut sebagai penyimpanan dalam dokumen asal, belum diverifikasi.

**Request:**

- Content-Type: `multipart/form-data`
- Field: `image` (file, required)

**Example (curl):**

```bash
curl -X POST https://api.example.invalid/api/v1/upload \
  -F "image=@photo.jpg"
```

**Response:**

```json
{
  "success": true,
  "message": "Image uploaded successfully",
  "data": {
    "url": "https://cdn.example.invalid/xxx-xxx-xxx.jpg",
    "filename": "xxx-xxx-xxx.jpg"
  }
}
```

**Validation:**

- Max file size: 5 MB
- Allowed extensions: `.jpg`, `.jpeg`, `.png`, `.webp`

---
