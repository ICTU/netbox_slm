from unittest import skip

from rest_framework import status

from netbox_slm.models import (
    SoftwareProduct,
    SoftwareProductVersion,
    SoftwareProductInstallation,
    SoftwareLicense,
)

from utilities.testing.api import APIViewTestCases

from .base import SlmBaseTestCase


class SoftwareProductViewSetTestCase(
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    # APIViewTestCases.DeleteObjectViewTestCase,
    SlmBaseTestCase,
):
    model = SoftwareProduct
    view_namespace = "plugins-api:netbox_slm"
    brief_fields = ["description", "display", "id", "name", "url"]

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.create_data = [
            {
                "name": "Test name - SoftwareProduct",
            }
        ]


class SoftwareProductVersionViewSetTestCase(
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    # APIViewTestCases.DeleteObjectViewTestCase,
    SlmBaseTestCase,
):
    model = SoftwareProductVersion
    view_namespace = "plugins-api:netbox_slm"
    brief_fields = ["description", "display", "id", "name", "url"]

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.create_data = [
            {
                "name": "Test name - SoftwareProductVersion",
                "software_product": cls.software_product.pk,
            }
        ]


class SoftwareProductInstallationViewSetTestCase(
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
    SlmBaseTestCase,
):
    model = SoftwareProductInstallation
    view_namespace = "plugins-api:netbox_slm"
    brief_fields = ["display", "id", "url"]

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.create_data = [
            {
                "device": cls.device.pk,
                "software_product": cls.software_product.pk,
                "version": cls.software_product_version.pk,
            }
        ]
        cls.bulk_update_data["cluster"] = cls.cluster.pk
        cls.bulk_update_data["device"] = None
        cls.bulk_update_data["virtualmachine"] = None

    @skip("Not yet working")
    def test_update_object(self): ...

    @skip("Not yet working")
    def test_update_object_with_etag(self): ...

    def test_create_with_version_of_other_product_fails(self):
        other_product = SoftwareProduct.objects.create(name="other product")
        other_version = SoftwareProductVersion.objects.create(name="other version", software_product=other_product)
        data = {
            "device": self.device.pk,
            "software_product": self.software_product.pk,
            "version": other_version.pk,
        }
        self.add_permissions("netbox_slm.add_softwareproductinstallation")
        # POSTing to the list endpoint is routed to the `create` action by DRF's router.
        response = self.client.post(self._get_list_url(), data, format="json", **self.header)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("does not belong to software product", response.data["version"][0])

    def test_create_with_license_of_other_product_fails(self):
        other_product = SoftwareProduct.objects.create(name="other product")
        other_license = SoftwareLicense.objects.create(
            name="other license", type="other type", software_product=other_product
        )
        data = {
            "device": self.device.pk,
            "software_product": self.software_product.pk,
            "version": self.software_product_version.pk,
            "license": other_license.pk,
        }
        self.add_permissions("netbox_slm.add_softwareproductinstallation")
        response = self.client.post(self._get_list_url(), data, format="json", **self.header)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("does not belong to software product", response.data["license"][0])


class SoftwareLicenseViewSetTestCase(
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
    SlmBaseTestCase,
):
    model = SoftwareLicense
    view_namespace = "plugins-api:netbox_slm"
    brief_fields = ["description", "display", "id", "name", "url"]

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.create_data = [
            {
                "name": "Test name - SoftwareLicense",
                "type": "Test type - SoftwareLicense",
                "software_product": cls.software_product.pk,
            }
        ]
        cls.bulk_update_data["type"] = "Test2"

    def test_create_with_version_of_other_product_fails(self):
        other_product = SoftwareProduct.objects.create(name="other product")
        other_version = SoftwareProductVersion.objects.create(name="other version", software_product=other_product)
        data = {
            "name": "bad license",
            "type": "bad type",
            "software_product": self.software_product.pk,
            "version": other_version.pk,
        }
        self.add_permissions("netbox_slm.add_softwarelicense")
        response = self.client.post(self._get_list_url(), data, format="json", **self.header)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("does not belong to software product", response.data["version"][0])
