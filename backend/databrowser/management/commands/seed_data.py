from django.core.management.base import BaseCommand
from databrowser.models import DataSource, DataRecord


class Command(BaseCommand):
    help = 'Seed the database with sample data for reverse data browsing'

    def handle(self, *args, **options):
        # Create data sources
        ip_source, created = DataSource.objects.get_or_create(
            name='IP Address Database',
            defaults={
                'description': 'Geo-location and network information for IP addresses',
                'data_type': 'IP Address',
                'source_url': 'https://example.com/ip-database'
            }
        )

        email_source, created = DataSource.objects.get_or_create(
            name='Email Reputation Database',
            defaults={
                'description': 'Email validation and reputation data',
                'data_type': 'Email',
                'source_url': 'https://example.com/email-database'
            }
        )

        domain_source, created = DataSource.objects.get_or_create(
            name='Domain WHOIS Database',
            defaults={
                'description': 'Domain registration and WHOIS information',
                'data_type': 'Domain',
                'source_url': 'https://example.com/domain-database'
            }
        )

        phone_source, created = DataSource.objects.get_or_create(
            name='Phone Number Database',
            defaults={
                'description': 'Phone number carrier and location information',
                'data_type': 'Phone',
                'source_url': 'https://example.com/phone-database'
            }
        )

        # Create sample IP records
        ip_data = [
            ('192.168.1.1', {'country': 'US', 'city': 'San Francisco', 'isp': 'Comcast', 'type': 'Private'}),
            ('8.8.8.8', {'country': 'US', 'city': 'Mountain View', 'isp': 'Google', 'type': 'Public'}),
            ('1.1.1.1', {'country': 'US', 'city': 'San Francisco', 'isp': 'Cloudflare', 'type': 'Public'}),
            ('172.16.0.1', {'country': 'N/A', 'city': 'N/A', 'isp': 'N/A', 'type': 'Private'}),
            ('10.0.0.1', {'country': 'N/A', 'city': 'N/A', 'isp': 'N/A', 'type': 'Private'}),
            ('203.0.113.1', {'country': 'AU', 'city': 'Sydney', 'isp': 'Example ISP', 'type': 'Public'}),
            ('198.51.100.1', {'country': 'US', 'city': 'New York', 'isp': 'Test Corp', 'type': 'Public'}),
        ]

        for ip, data in ip_data:
            DataRecord.objects.get_or_create(
                identifier=ip,
                data_source=ip_source,
                defaults={'data': data}
            )

        # Create sample email records
        email_data = [
            ('admin@example.com', {'valid': True, 'reputation': 'high', 'domain': 'example.com', 'mailbox': 'admin'}),
            ('user@gmail.com', {'valid': True, 'reputation': 'high', 'domain': 'gmail.com', 'mailbox': 'user'}),
            ('test@test.com', {'valid': True, 'reputation': 'medium', 'domain': 'test.com', 'mailbox': 'test'}),
            ('spam@bad.com', {'valid': False, 'reputation': 'low', 'domain': 'bad.com', 'mailbox': 'spam'}),
            ('support@company.com', {'valid': True, 'reputation': 'high', 'domain': 'company.com', 'mailbox': 'support'}),
        ]

        for email, data in email_data:
            DataRecord.objects.get_or_create(
                identifier=email,
                data_source=email_source,
                defaults={'data': data}
            )

        # Create sample domain records
        domain_data = [
            ('example.com', {'registrar': 'Example Registrar', 'created': '1995-08-13', 'status': 'active'}),
            ('google.com', {'registrar': 'MarkMonitor', 'created': '1997-09-15', 'status': 'active'}),
            ('github.com', {'registrar': 'MarkMonitor', 'created': '2007-10-09', 'status': 'active'}),
            ('test-domain.com', {'registrar': 'GoDaddy', 'created': '2020-01-01', 'status': 'expired'}),
            ('sample.org', {'registrar': 'NameCheap', 'created': '2015-05-20', 'status': 'active'}),
        ]

        for domain, data in domain_data:
            DataRecord.objects.get_or_create(
                identifier=domain,
                data_source=domain_source,
                defaults={'data': data}
            )

        # Create sample phone records
        phone_data = [
            ('+1-555-123-4567', {'country': 'US', 'carrier': 'Verizon', 'type': 'mobile', 'location': 'California'}),
            ('+1-555-987-6543', {'country': 'US', 'carrier': 'AT&T', 'type': 'landline', 'location': 'New York'}),
            ('+44-20-1234-5678', {'country': 'UK', 'carrier': 'BT', 'type': 'landline', 'location': 'London'}),
            ('+81-3-1234-5678', {'country': 'JP', 'carrier': 'NTT', 'type': 'landline', 'location': 'Tokyo'}),
            ('+61-2-1234-5678', {'country': 'AU', 'carrier': 'Telstra', 'type': 'mobile', 'location': 'Sydney'}),
        ]

        for phone, data in phone_data:
            DataRecord.objects.get_or_create(
                identifier=phone,
                data_source=phone_source,
                defaults={'data': data}
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with sample data'))
