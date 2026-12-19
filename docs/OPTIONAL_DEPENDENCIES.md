# Production adapter dependency pins

These pins target CPython 3.12 on Linux. The PostgreSQL adapter uses Psycopg’s binary distribution. The S3-compatible adapter uses Boto3 with its standard HTTP transport. The list includes the adapters’ transitive runtime requirements.

```text
psycopg[binary]==3.3.10
psycopg-binary==3.3.10
typing-extensions==4.16.0
boto3==1.44.23
botocore==1.44.23
s3transfer==0.19.3
jmespath==1.1.0
python-dateutil==2.9.0.post0
six==1.17.0
urllib3==2.8.0
```

## Source notes

Release metadata checked on 13 December 2026. The ten applicable dependency edges were checked with Python packaging specifiers for the specified interpreter, platform and extras. Production service connectivity and installed integration tests are covered separately in the test report.

| Distribution | Dependency evidence |
| --- | --- |
| Psycopg | On Python 3.12 it requires typing-extensions 4.6 or newer. Its binary extra selects the matching psycopg-binary version. PyPI publishes the CPython 3.12 GNU/Linux x86-64 wheel. [Wheel metadata](https://www.piwheels.org/simple/psycopg/psycopg-3.3.10-py3-none-any.whl.metadata) and [binary release files](https://pypi.org/project/psycopg-binary/3.3.10/#files) |
| Boto3 | The selected SDK accepts botocore from 1.44.23 through the remaining 1.44.x series, s3transfer 0.19.x and jmespath below 2. [Wheel metadata](https://www.piwheels.org/simple/boto3/boto3-1.44.23-py3-none-any.whl.metadata) |
| Botocore | Its required packages are jmespath, python-dateutil below 3 and urllib3 below 3. urllib3 2.2.0 is explicitly excluded by this release. [Wheel metadata](https://www.piwheels.org/simple/botocore/botocore-1.44.23-py3-none-any.whl.metadata) |
| S3Transfer and dateutil | The selected S3Transfer accepts the pinned botocore. The selected dateutil requires six 1.5 or newer. [S3Transfer metadata](https://www.piwheels.org/simple/s3transfer/s3transfer-0.19.3-py3-none-any.whl.metadata) and [dateutil metadata](https://www.piwheels.org/simple/python-dateutil/python_dateutil-2.9.0.post0-py2.py3-none-any.whl.metadata) |
| Remaining distributions | Published versions and platform-independent distributions. [typing-extensions](https://pypi.org/project/typing-extensions/4.16.0/), [jmespath](https://pypi.org/project/jmespath/1.1.0/), [six](https://pypi.org/project/six/1.17.0/) and [urllib3](https://pypi.org/project/urllib3/2.8.0/) |
