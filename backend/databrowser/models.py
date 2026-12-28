from django.db import models


class DataSource(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    data_type = models.CharField(max_length=100, help_text="Type of data (e.g., IP, Email, Phone, Domain)")
    source_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class DataRecord(models.Model):
    data_source = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name='records')
    identifier = models.CharField(max_length=500, help_text="The data value to lookup (e.g., IP address, email)")
    data = models.JSONField(help_text="Associated data for this identifier")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.identifier} ({self.data_source.name})"


class ReverseLookup(models.Model):
    query = models.CharField(max_length=500, help_text="The search query")
    results = models.JSONField(help_text="Lookup results")
    data_source = models.ForeignKey(DataSource, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Lookup: {self.query}"
