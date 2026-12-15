"""Tests for MQTT client configuration and MeshCore JWT auth."""

import base64
import json
import ssl

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from bbs.config import MqttBrokerConfig, MqttConfig, MqttTlsConfig
from bbs.mqtt import MqttPublisher, _create_meshcore_jwt


class TestMeshCoreJwt:
    def test_jwt_structure_and_signature_verify(self):
        priv = Ed25519PrivateKey.generate()
        seed_hex = priv.private_bytes_raw().hex()
        pub_hex = priv.public_key().public_bytes_raw().hex().upper()

        token = _create_meshcore_jwt(pub_hex, seed_hex, audience="mqtt.example.org")
        header_b64, payload_b64, sig_b64 = token.split(".")

        def _pad(s: str) -> bytes:
            return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

        header = json.loads(_pad(header_b64))
        payload = json.loads(_pad(payload_b64))

        assert header == {"alg": "EdDSA", "typ": "JWT"}
        assert payload["publicKey"] == pub_hex
        assert payload["aud"] == "mqtt.example.org"
        assert payload["exp"] > payload["iat"]

        # Verify Ed25519 signature against the public key
        priv.public_key().verify(_pad(sig_b64), f"{header_b64}.{payload_b64}".encode("ascii"))


class TestMqttClientKwargs:
    def test_openhops_websocket_jwt_and_tls_kwargs(self):
        priv = Ed25519PrivateKey.generate()
        seed_hex = priv.private_bytes_raw().hex()
        pub_hex = priv.public_key().public_bytes_raw().hex().upper()

        broker = MqttBrokerConfig(
            name="openhops",
            enabled=True,
            host="mqtt.example.org",
            port=443,
            transport="websockets",
            use_jwt_auth=True,
            audience="mqtt.example.org",
            tls=MqttTlsConfig(enabled=True, verify=False),
        )
        pub = MqttPublisher(
            MqttConfig(iata_code="MSN", brokers=[broker]),
            device_name="BBS",
            public_key=pub_hex,
            private_key=seed_hex,
        )

        kwargs = pub._build_client_kwargs(broker)
        assert kwargs["hostname"] == "mqtt.example.org"
        assert kwargs["port"] == 443
        assert kwargs["transport"] == "websockets"
        assert kwargs["username"] == f"v1_{pub_hex}"
        assert kwargs["password"].count(".") == 2
        assert isinstance(kwargs["tls_context"], ssl.SSLContext)
        assert kwargs["tls_context"].verify_mode == ssl.CERT_NONE

    def test_missing_private_key_raises_when_jwt_enabled(self):
        broker = MqttBrokerConfig(host="mqtt.example.org", use_jwt_auth=True)
        pub = MqttPublisher(MqttConfig(brokers=[broker]), device_name="BBS", public_key="ABCD")

        with pytest.raises(ValueError, match="use_jwt_auth requires private_key"):
            pub._build_client_kwargs(broker)
