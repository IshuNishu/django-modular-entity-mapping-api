# Django Intern Assignment — Modular Entity & Mapping System

A modular Django REST Framework backend for managing **Vendors**, **Products**, **Courses**, **Certifications**, and their hierarchical mappings.

All APIs are built using **APIView only** (no ViewSets, GenericAPIView, mixins, or routers).  
API documentation is auto-generated using **drf-yasg** (Swagger + ReDoc).

---

## Project Structure

```
django_project/
├── core/                          # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── utils.py                       # Shared: TimestampedModel, helper functions
│
├── vendor/                        # Master app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
├── product/                       # Master app
├── course/                        # Master app
├── certification/                 # Master app
│
├── vendor_product_mapping/        # Mapping app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
├── product_course_mapping/        # Mapping app
├── course_certification_mapping/  # Mapping app
│
├── management/
│   └── commands/
│       └── seed_data.py           # Seed data command
│
├── requirements.txt
└── manage.py
```

---

## Setup Instructions

### 1. Clone / unzip the project

```bash
unzip django_project.zip
cd django_project
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply migrations

```bash
python manage.py makemigrations vendor product course certification vendor_product_mapping product_course_mapping course_certification_mapping
python manage.py migrate
```

### 5. Create a superuser (for Django Admin)

```bash
python manage.py createsuperuser
```

### 6. (Optional) Seed sample data

```bash
# Seed with sample data
python manage.py seed_data

# Re-seed (clear all data first)
python manage.py seed_data --clear
```

### 7. Run the development server

```bash
python manage.py runserver
```

---

## Installed Apps

```python
INSTALLED_APPS = [
    # Third party
    'rest_framework',
    'drf_yasg',
    # Master apps
    'vendor',
    'product',
    'course',
    'certification',
    # Mapping apps
    'vendor_product_mapping',
    'product_course_mapping',
    'course_certification_mapping',
]
```

---

## API Documentation

Once the server is running, visit:

| URL | Description |
|-----|-------------|
| `http://127.0.0.1:8000/swagger/` | Swagger UI — interactive API explorer |
| `http://127.0.0.1:8000/redoc/` | ReDoc — clean reference documentation |
| `http://127.0.0.1:8000/swagger.json` | Raw OpenAPI schema (JSON) |
| `http://127.0.0.1:8000/admin/` | Django Admin panel |

---

## API Endpoints

### Master Entities

| Method | URL | Action |
|--------|-----|--------|
| GET | `/api/vendors/` | List all vendors |
| POST | `/api/vendors/` | Create a vendor |
| GET | `/api/vendors/<id>/` | Retrieve a vendor |
| PUT | `/api/vendors/<id>/` | Full update |
| PATCH | `/api/vendors/<id>/` | Partial update |
| DELETE | `/api/vendors/<id>/` | Soft delete (sets `is_active=False`) |

Same pattern for `/api/products/`, `/api/courses/`, `/api/certifications/`.

### Mapping Entities

| Method | URL | Action |
|--------|-----|--------|
| GET | `/api/vendor-product-mappings/` | List mappings |
| POST | `/api/vendor-product-mappings/` | Create mapping |
| GET | `/api/vendor-product-mappings/<id>/` | Retrieve |
| PUT | `/api/vendor-product-mappings/<id>/` | Full update |
| PATCH | `/api/vendor-product-mappings/<id>/` | Partial update |
| DELETE | `/api/vendor-product-mappings/<id>/` | Soft delete |

Same pattern for `/api/product-course-mappings/` and `/api/course-certification-mappings/`.

---

## Query Parameter Filtering

All list endpoints support `?is_active=true/false`.

### Relation-aware filters

| URL | Effect |
|-----|--------|
| `/api/products/?vendor_id=1` | Products mapped to vendor #1 |
| `/api/courses/?product_id=2` | Courses mapped to product #2 |
| `/api/certifications/?course_id=3` | Certifications mapped to course #3 |
| `/api/vendor-product-mappings/?vendor_id=1` | VP mappings for vendor #1 |
| `/api/vendor-product-mappings/?primary_mapping=true` | Only primary VP mappings |
| `/api/product-course-mappings/?product_id=2` | PC mappings for product #2 |
| `/api/course-certification-mappings/?course_id=3` | CC mappings for course #3 |

---

## Validation Rules

| Rule | Behaviour |
|------|-----------|
| Required fields | `name` and `code` are required on all master entities |
| Unique code | Each master entity `code` must be globally unique |
| Blank name/code | Rejected with a descriptive error |
| Duplicate mapping | Same parent-child pair cannot be inserted twice |
| Primary mapping | Only one `primary_mapping=True` allowed per parent at each level |
| FK validation | Parent/child must exist and be active |

---

## API Usage Examples

### Create a Vendor

```bash
curl -X POST http://127.0.0.1:8000/api/vendors/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme Corp", "code": "ACME01", "description": "A great vendor"}'
```

### Create a Product

```bash
curl -X POST http://127.0.0.1:8000/api/products/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Cloud Suite", "code": "PRD001", "description": "Cloud product"}'
```

### Create a Vendor → Product Mapping (primary)

```bash
curl -X POST http://127.0.0.1:8000/api/vendor-product-mappings/ \
  -H "Content-Type: application/json" \
  -d '{"vendor": 1, "product": 1, "primary_mapping": true}'
```

### Duplicate mapping — will be rejected

```bash
curl -X POST http://127.0.0.1:8000/api/vendor-product-mappings/ \
  -H "Content-Type: application/json" \
  -d '{"vendor": 1, "product": 1, "primary_mapping": false}'
# Response: 400 — "A mapping between this vendor and product already exists."
```

### Second primary mapping — will be rejected

```bash
curl -X POST http://127.0.0.1:8000/api/vendor-product-mappings/ \
  -H "Content-Type: application/json" \
  -d '{"vendor": 1, "product": 2, "primary_mapping": true}'
# Response: 400 — "This vendor already has a primary product mapping."
```

### Filter products by vendor

```bash
curl http://127.0.0.1:8000/api/products/?vendor_id=1
```

### Soft delete a vendor

```bash
curl -X DELETE http://127.0.0.1:8000/api/vendors/1/
# Response: 200 — "Vendor deactivated successfully."
```

---

## Technical Design

### Abstract Base Model (`utils.py`)

All models inherit from `TimestampedModel` which provides `created_at` and `updated_at` auto-managed timestamps.

### APIView pattern

Each resource has two view classes:
- `<Entity>ListCreateView` — handles `GET` (list) and `POST` (create)
- `<Entity>DetailView` — handles `GET`, `PUT`, `PATCH`, `DELETE` for a single record

No ViewSets, GenericAPIView, mixins, or routers are used anywhere.

### Soft Delete

`DELETE` endpoints set `is_active=False` rather than removing the record. This preserves referential integrity and audit history.

### Custom error handling

All views return structured error responses:
```json
{"errors": {"field": ["error message"]}}
{"error": "Object not found."}
```

---

## Bonus Features Implemented

- ✅ Soft delete using `is_active`
- ✅ Shared abstract base model (`TimestampedModel`) for timestamps
- ✅ Custom utility function for safe object fetching (`get_object_or_404_custom`)
- ✅ Seed data management command (`python manage.py seed_data`)
- ✅ Nested readable field names in mapping serializers (e.g. `vendor_name`, `product_name`)
- ✅ Full drf-yasg Swagger + ReDoc documentation with request/response schemas and query param docs
