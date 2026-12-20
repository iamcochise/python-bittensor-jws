.. JSON Web Tokens (JWTs) for Bittensor documentation master file, created by
   sphinx-quickstart on Sat Dec 19 17:04:28 2026.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.

:tocdepth: 2

===========================
Welcome to JOSE x Bittensor
===========================
.. module:: bittensor_jws

The :mod:`bittensor_jws` package provides an interface to create JSON Web
Tokens (JWTs) and sign them using Bittensor hotkeys. It supports Ed25519,
Sr25519, and ML-DSA-65 hotkeys, enabling integration with standard
authentication and authorization protocols such as OAuth 2.x as well as
broader PKIX workflows.

Installation
============
The :mod:`bittensor_jws` package can be installed from the Python package index:

.. code-block:: bash

   pip install bittensor-jws


A development environment can be created by cloning from Github:

.. code-block:: bash

   git clone https://github.com/iamcochise/python-bittensor-jws.git
   cd ./python-bittensor-jws
   make env


To run the examples below, alternatively a Docker container may be spawned with
the following command:

.. code-block:: bash

   docker run --pull=always --rm -it cochise/python-bittensor-jws:mainline

This Docker image starts a container with a Python shell and the public interface
of the :mod:`bittensor_jws` package imported into the global namespace. It also
contains a wallet named ``alice`` and the hotkeys ``ed25519``, ``sr25519``,
and ``mldsa65``.

If you want to create the keys used in the examples on your local machine, run
the following command in a terminal:

.. code-block:: bash

   btcli wallet new-coldkey -w alice --crypto-type ed --no-password &&\
      btcli wallet new-hotkey  -w alice -H ed25519 --crypto-type ed &&\
      btcli wallet new-hotkey  -w alice -H sr25519 --crypto-type sr &&\
      btcli wallet new-hotkey  -w alice -H mldsa65 --crypto-type ms &&\
      btcli wallet new-hotkey  -w alice -H falcon512 --crypto-type falcon512 &&\
      btcli wallet new-hotkey  -w alice -H falcon1024 --crypto-type falcon1024


.. warning::

   Make sure you don't have a local wallet named ``alice``.

Basic usage
===========

.. literalinclude:: ../tests/test_example_basic.py
    :language: python
    :dedent: 4
    :start-after: # [start: example1]
    :end-before: # [end: example1]

Copy the output and head over to `jwt.io`_ and inspect the contents
of the token. The result can also be inspected using the :func:`unpack_token()`
function:

.. literalinclude:: ../tests/test_example_basic.py
    :language: python
    :dedent: 4
    :start-after: # [start: example2]
    :end-before: # [end: example2]

.. _jwt.io: https://jwt.io

.. warning::

   The :func:`unpack_token()` function does not validate the
   signature of the JWT.

Note that ``jwk`` in the return value of :func:`unpack_token()` may be ``None``
if no JSON Web Key (JWK) was included in the JWS protected header. While
:mod:`bittensor_jws` adds the (public) JWK to the ``jwk`` parameter of the JWS protected
header when invoking :func:`sign_claims()`, not all libraries do this by default.

If you are running the examples in the Docker environment, run the following
command in a separate terminal:

.. code-block:: bash

   docker run --rm -it cochise/python-bittensor-jws:mainline\
      bash -c 'cat ~/.bittensor/wallets/alice/hotkeys/ed25519 | jq'


This prints the contents of the ``ed25519`` hotkey in the wallet ``alice`` to
the terminal. Then head back to the other terminal, where we then prove
that the JWK included in the JWS header actually is generated from
this hotkey:

.. literalinclude:: ../tests/test_example_basic.py
    :language: python
    :dedent: 4
    :start-after: # [start: example3]
    :end-before: # [end: example3]

The :func:`jwk_ss58_address()` calculates the SS58 address based on the
key properties. It should equal the ``ss58Address`` in the wallet and
hotkey at ``~/.bittensor/wallets/alice/hotkeys/ed25519``.

A more complete JWT can be created using the :func:`create_assertion()`
function. This function creates a self-asserted identity token which
may prove the ownership of a specific SS58 address:

.. literalinclude:: ../tests/test_example_basic.py
    :language: python
    :dedent: 4
    :start-after: # [start: example4]
    :end-before: # [end: example4]

This concludes the basic usage of :mod:`bittensor_jws`.


Background and use cases
========================
Many Bittensor subnets operate off-chain coordinator services alongside the
network — such as artifact upload gateways, evaluation task queues, hosted
tool proxies, and validator or miner portals. Historically, each subnet owner
had to implement custom request-signing headers, nonce stores, or static API
keys distributed out-of-band.

While Bittensor's built-in ``bt.http_auth`` (``btauth/1``) protocol solves
per-request point-to-point authentication between two Bittensor hotkeys,
it binds each signature to a single receiver hotkey and HTTP request, and
does not support post-quantum schemes (ML-DSA / Falcon).

:mod:`bittensor_jws` enables an alternative pattern based on standard JOSE
primitives and OAuth 2.0 Token Exchange (:rfc:`8693`).

Standardized authentication and authorization with off-chain services
---------------------------------------------------------------------

1. **Offline client assertion:** A miner or validator loads its local hotkey
   from ``~/.bittensor/wallets`` and signs a short-lived self-asserted JWT
   containing its ``ss58Address`` and embedded public ``jwk`` — without any
   client-side RPC calls to the metagraph.
2. **STS verification:** A Security Token Service (STS) deployed by the subnet
   maintainers (or a collaboration of subnet maintainers) verifies the assertion
   signature, proves that the ``jwk`` maps to the claimed SS58 address, and
   queries the Bittensor metagraph to determine subnet membership, UID, stake,
   and role (miner vs. validator).
3. **Standardized downstream access tokens:** The STS exchanges the assertion for
   a compact access token (for example, an :rfc:`9068` OAuth JWT access token
   with ``typ`` set to ``at+jwt`` and signed with a ``jku``-discoverable key
   using a widely supported algorithm such as ``ES256``, ``EdDSA``, or
   ``Ed25519``) that subnet backend services and third-party APIs can verify
   with standard JWT/JWKS middleware, without needing Bittensor-specific
   cryptography or metagraph access. The service (resource server) only needs
   to have the public keys of the STS or whitelist its ``jku`` URI.


Securing validator-miner traffic
--------------------------------
JWT-based access tokens issued by an STS may also be used to secure
validator-miner traffic within a subnet, as an alternative to Bittensor-specific
per-request signing protocols such as ``bt.http_auth`` (``btauth/1``) or
Epistula.

Instead of performing asymmetric wallet signature verification and metagraph
lookups on every individual request, a miner or validator can exchange its
hotkey assertion once at an STS for a compact :rfc:`9068` ``at+jwt`` scoped
to its subnet role (for example ``bittensor.org:<network>:netuid:<netuid>:validator``)
and targeted at the peer's ``aud``. Receiving axons can then verify incoming
requests using standard JWT/JWKS middleware via the STS ``jku`` endpoint—even
behind reverse proxies or load balancers, and regardless of whether the caller's
underlying hotkey uses Sr25519, Ed25519, or ML-DSA-65.

To prevent stolen tokens from being replayed against other peers or endpoints,
the STS can issue sender-constrained tokens using the ``cnf`` claim
(:rfc:`7800`)—such as :rfc:`9449` DPoP (``cnf.jkt``) or mutual TLS
(:rfc:`8705`). With DPoP, each request includes a lightweight proof bound to the
HTTP method (``htm``), target URI (``htu``), token hash (``ath``), and a
unique ``jti`` (optionally paired with a server-supplied ``DPoP-Nonce``),
preserving per-request replay protection without repeating heavy wallet
cryptography on every call.

This also relieves both miners and validators from having to run a Subtensor
node or maintain a metagraph cache solely for request authentication; instead,
they can rely entirely on standard JOSE libraries and the public keys of the
STS designated by the subnet owners.

A well-known authorization scope
--------------------------------
A core property of the OAuth 2.x protocol is the authorization ``scope``. By implementing
an STS (or other OAuth 2.x compatible scheme to obtain an access token), authenticating
and authorizing requests is significantly simplified. The :mod:`bittensor_jws` package drafts
the following OAuth 2.x scope values:

+--------------------------------------------------------+-----------------------------------------------------------------------+
| **Scope**                                              | **Description**                                                       |
+========================================================+=======================================================================+
| ``bittensor.org:<network>:registered``                 | The hotkey is registered on any subnet on network ``network``.        |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:miner``                      | The hotkey is registered on any subnet on network ``network``         |
|                                                        | as a *miner* (or comparable role).                                    |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:validator``                  | The hotkey is registered on any subnet on network ``network``         |
|                                                        | as a *validator* (or comparable role).                                |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:netuid:<netuid>``            | The hotkey is registered on subnet ``netuid`` on network ``network``  |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:netuid:<netuid>:miner``      | The hotkey is registered on subnet ``netuid`` on network ``network``  |
|                                                        | as a *miner* (or comparable role).                                    |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:netuid:<netuid>:validator``  | The hotkey is registered on subnet ``netuid`` on network ``network``  |
|                                                        | as a *validator* (or comparable role).                                |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:netuid:<netuid>:owner``      | The hotkey is associated on subnet ``netuid`` on network ``network``  |
|                                                        | with the *owner* (coldkey).                                           |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:netuid:<netuid>:min-stake``  | The hotkey has at least a pre-defined amount of stake (or delegated   |
|                                                        | stake) agreed upon between the authorization server and the           |
|                                                        | subnet owners, in this specific ``netuid``.                           |
+--------------------------------------------------------+-----------------------------------------------------------------------+
| ``bittensor.org:<network>:netuid:<netuid>:immune``     | The hotkey is in its immunity period on subnet ``netuid`` on network  |
|                                                        | ``network``.                                                          |
+--------------------------------------------------------+-----------------------------------------------------------------------+

Note that ``network`` is an existing Bittensor network (e.g. ``finney``, ``test``). Additional scope values may be
specified by the STS (the authorization server) on a per-subnet basis. The authentication and authorization flow then
becomes as follows:

1. The client (e.g. a miner or validator) signs an assertion with its hotkey private key.
2. It then presents the assertion to the STS and specifies the scope.
3. The STS verifies the assertion and determines if the hotkey satisfies the rules
   for the requested scope. If satisfied, it then issues a standard :rfc:`9068`
   access token with the requested scope.
4. The resource server verifies that the access token was signed by the STS,
   matches its audience and is not expired, and that the ``scope`` claim
   contains the scope it requires (as well as the requirements set out by
   :rfc:`7515`, :rfc:`7519`, and :rfc:`9068`).

Further (quantum-resistant) PKIX integration
--------------------------------------------
The :mod:`bittensor_jws` package is also a stepping stone toward broader X.509
and PKIX integration for Bittensor applications, such as quantum-resistant mTLS.
The same key-derivation techniques used in :mod:`bittensor_jws` can be used to
generate :rfc:`9881` X.509 certificates and CSRs from Bittensor hotkeys, for
example to secure validator-miner traffic.


Security considerations
=======================

* **Standard token verification**: The consuming application must verify
  the token according to the rules specified in :rfc:`7515` and
  :rfc:`7519`.
* **Bind the embedded "jwk" to "sub" / "iss":** Because the public key
  is carried inside the JWS protected header, a verifier MUST NOT trust
  ``jwk`` solely because the signature is valid. Always derive the SS58
  address using :func:`jwk_ss58_address()` (checking both standard
  ``profile=5`` and rotating ``profile=4`` descriptors for ML-DSA-65) and
  verify that it equals the asserted ``iss``/``sub`` address.
* **Enforce an explicit algorithm allowlist:** Only accept the expected
  asymmetric algorithms (e.g. ``Ed25519`` / ``EdDSA``, ``Sr25519``,
  ``ML-DSA-65``). Never allow ``none`` or symmetric algorithms such as
  ``HS256``.
* **Use hotkeys, not coldkeys:** Identity assertions should only be signed
  with a hotkey. Never place coldkey seeds in application containers or
  CI/CD environments.
* **Rotating ("--type hashed") accounts:** For rotating accounts, the SS58
  address is permanently anchored to the generation-0 key descriptor. Using
  generation 0 for off-chain assertions keeps clients offline and decouples
  them from on-chain key rotation. Ensure at least one on-chain transaction
  has finalized (``generation >= 1``) so the generation-0 key is retired from
  on-chain spending.
* **Replay protection and short TTLs:** Assertions are bearer proofs within
  their validity window. Keep ``ttl`` short (for example 60–300 seconds),
  validate ``aud`` strictly against the target STS endpoint, and track ``jti``
  values until ``exp`` on the server.
* **Treat unpack_token() as untrusted input:** As noted above,
  :func:`unpack_token()` only decodes the token and does not verify its
  signature or claims.


Public interface
================

.. autofunction:: create_assertion

.. autofunction:: jwk_ss58_address

.. autofunction:: unpack_token


Known issues
============

- In absence of a lightweight Python library for FN-DSA signatures (Falcon),
  hotkeys of this type are not (yet) supported.


About the author
================
I have over 15 years of experience in software development and highly
available cloud infrastructure. My work centers on practical PKIX,
developer experience, and applied digital security. 


Support this project
====================
If you find :mod:`bittensor_jws` useful and would like to support its
continued development and maintenance, TAO donations can be sent to the
following address:

.. code-block:: text

   5DAYQ3eJM9w7joM2ynMoiw5t18qPasaHwRdPJSkQ4K5tNrWa