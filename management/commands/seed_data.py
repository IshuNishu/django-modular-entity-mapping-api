"""
Management command to populate the database with sample/seed data.

Usage:
    python manage.py seed_data
    python manage.py seed_data --clear   # clears existing data first
"""

from django.core.management.base import BaseCommand
from vendor.models import Vendor
from product.models import Product
from course.models import Course
from certification.models import Certification
from vendor_product_mapping.models import VendorProductMapping
from product_course_mapping.models import ProductCourseMapping
from course_certification_mapping.models import CourseCertificationMapping


class Command(BaseCommand):
    help = 'Seed the database with sample data for all master entities and mappings.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all existing data before seeding.',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            CourseCertificationMapping.objects.all().delete()
            ProductCourseMapping.objects.all().delete()
            VendorProductMapping.objects.all().delete()
            Certification.objects.all().delete()
            Course.objects.all().delete()
            Product.objects.all().delete()
            Vendor.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('All data cleared.\n'))

        self.stdout.write('Seeding vendors...')
        vendors = []
        vendor_data = [
            {'name': 'TechNova Solutions', 'code': 'VND001', 'description': 'Leading technology solutions provider.'},
            {'name': 'EduBridge Corp', 'code': 'VND002', 'description': 'Bridging the gap between education and industry.'},
            {'name': 'SkillForge Ltd', 'code': 'VND003', 'description': 'Professional skill development company.'},
        ]
        for data in vendor_data:
            vendor, created = Vendor.objects.get_or_create(code=data['code'], defaults=data)
            vendors.append(vendor)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {vendor}')

        self.stdout.write('Seeding products...')
        products = []
        product_data = [
            {'name': 'Cloud Computing Suite', 'code': 'PRD001', 'description': 'End-to-end cloud solutions.'},
            {'name': 'Data Science Platform', 'code': 'PRD002', 'description': 'Tools for data analysis and ML.'},
            {'name': 'Cybersecurity Bundle', 'code': 'PRD003', 'description': 'Comprehensive security training.'},
            {'name': 'Web Development Kit', 'code': 'PRD004', 'description': 'Full-stack web development resources.'},
        ]
        for data in product_data:
            product, created = Product.objects.get_or_create(code=data['code'], defaults=data)
            products.append(product)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {product}')

        self.stdout.write('Seeding courses...')
        courses = []
        course_data = [
            {'name': 'AWS Fundamentals', 'code': 'CRS001', 'description': 'Introduction to Amazon Web Services.'},
            {'name': 'Python for Data Science', 'code': 'CRS002', 'description': 'Python programming for data analysis.'},
            {'name': 'Ethical Hacking Basics', 'code': 'CRS003', 'description': 'Foundations of ethical hacking.'},
            {'name': 'React & Node.js Bootcamp', 'code': 'CRS004', 'description': 'Full-stack JavaScript development.'},
            {'name': 'Machine Learning A-Z', 'code': 'CRS005', 'description': 'Comprehensive ML course.'},
        ]
        for data in course_data:
            course, created = Course.objects.get_or_create(code=data['code'], defaults=data)
            courses.append(course)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {course}')

        self.stdout.write('Seeding certifications...')
        certs = []
        cert_data = [
            {'name': 'AWS Certified Cloud Practitioner', 'code': 'CRT001', 'description': 'Entry-level AWS certification.'},
            {'name': 'Certified Data Scientist', 'code': 'CRT002', 'description': 'Professional data science credential.'},
            {'name': 'CEH - Certified Ethical Hacker', 'code': 'CRT003', 'description': 'Globally recognised ethical hacking cert.'},
            {'name': 'Full Stack Developer Certificate', 'code': 'CRT004', 'description': 'Credential for full-stack web development.'},
            {'name': 'TensorFlow Developer Certificate', 'code': 'CRT005', 'description': 'Google-backed ML certification.'},
        ]
        for data in cert_data:
            cert, created = Certification.objects.get_or_create(code=data['code'], defaults=data)
            certs.append(cert)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {cert}')

        self.stdout.write('Seeding vendor-product mappings...')
        vp_mappings = [
            # vendors[0] → TechNova: Cloud + Data Science (Cloud is primary)
            {'vendor': vendors[0], 'product': products[0], 'primary_mapping': True},
            {'vendor': vendors[0], 'product': products[1], 'primary_mapping': False},
            # vendors[1] → EduBridge: Cybersecurity (primary) + Web Dev
            {'vendor': vendors[1], 'product': products[2], 'primary_mapping': True},
            {'vendor': vendors[1], 'product': products[3], 'primary_mapping': False},
            # vendors[2] → SkillForge: Data Science (primary)
            {'vendor': vendors[2], 'product': products[1], 'primary_mapping': True},
        ]
        for data in vp_mappings:
            mapping, created = VendorProductMapping.objects.get_or_create(
                vendor=data['vendor'], product=data['product'],
                defaults={'primary_mapping': data['primary_mapping']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {mapping}')

        self.stdout.write('Seeding product-course mappings...')
        pc_mappings = [
            # Cloud Computing Suite → AWS Fundamentals (primary)
            {'product': products[0], 'course': courses[0], 'primary_mapping': True},
            # Data Science Platform → Python for DS (primary) + ML A-Z
            {'product': products[1], 'course': courses[1], 'primary_mapping': True},
            {'product': products[1], 'course': courses[4], 'primary_mapping': False},
            # Cybersecurity Bundle → Ethical Hacking (primary)
            {'product': products[2], 'course': courses[2], 'primary_mapping': True},
            # Web Dev Kit → React & Node (primary)
            {'product': products[3], 'course': courses[3], 'primary_mapping': True},
        ]
        for data in pc_mappings:
            mapping, created = ProductCourseMapping.objects.get_or_create(
                product=data['product'], course=data['course'],
                defaults={'primary_mapping': data['primary_mapping']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {mapping}')

        self.stdout.write('Seeding course-certification mappings...')
        cc_mappings = [
            # AWS Fundamentals → AWS Cloud Practitioner (primary)
            {'course': courses[0], 'certification': certs[0], 'primary_mapping': True},
            # Python for DS → Certified Data Scientist (primary)
            {'course': courses[1], 'certification': certs[1], 'primary_mapping': True},
            # Ethical Hacking → CEH (primary)
            {'course': courses[2], 'certification': certs[2], 'primary_mapping': True},
            # React & Node → Full Stack Cert (primary)
            {'course': courses[3], 'certification': certs[3], 'primary_mapping': True},
            # ML A-Z → TensorFlow Cert (primary)
            {'course': courses[4], 'certification': certs[4], 'primary_mapping': True},
        ]
        for data in cc_mappings:
            mapping, created = CourseCertificationMapping.objects.get_or_create(
                course=data['course'], certification=data['certification'],
                defaults={'primary_mapping': data['primary_mapping']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {mapping}')

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding complete!'))
        self.stdout.write(self.style.SUCCESS(
            f'  Vendors: {Vendor.objects.count()} | '
            f'Products: {Product.objects.count()} | '
            f'Courses: {Course.objects.count()} | '
            f'Certifications: {Certification.objects.count()}'
        ))
        self.stdout.write(self.style.SUCCESS(
            f'  VP Mappings: {VendorProductMapping.objects.count()} | '
            f'PC Mappings: {ProductCourseMapping.objects.count()} | '
            f'CC Mappings: {CourseCertificationMapping.objects.count()}'
        ))
