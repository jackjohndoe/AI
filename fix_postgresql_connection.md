# Fix PostgreSQL Connection Error - Local Solutions

## Quick Fix: Use H2 In-Memory Database (Recommended for Development)

This requires **NO installation** and works immediately.

### Step 1: Add H2 Dependency to `pom.xml`

```xml
<dependency>
    <groupId>com.h2database</groupId>
    <artifactId>h2</artifactId>
    <scope>runtime</scope>
</dependency>
```

### Step 2: Update `application.properties` or `application.yml`

**For application.properties:**
```properties
# Comment out or remove PostgreSQL config
# spring.datasource.url=jdbc:postgresql://localhost:5432/yourdb
# spring.datasource.username=postgres
# spring.datasource.password=postgres

# Use H2 instead
spring.datasource.url=jdbc:h2:mem:testdb
spring.datasource.driverClassName=org.h2.Driver
spring.datasource.username=sa
spring.datasource.password=

# H2 Console (optional - for viewing data)
spring.h2.console.enabled=true
spring.h2.console.path=/h2-console

# JPA settings
spring.jpa.database-platform=org.hibernate.dialect.H2Dialect
spring.jpa.hibernate.ddl-auto=create-drop
```

**For application.yml:**
```yaml
spring:
  datasource:
    url: jdbc:h2:mem:testdb
    driverClassName: org.h2.Driver
    username: sa
    password: 
  h2:
    console:
      enabled: true
      path: /h2-console
  jpa:
    database-platform: org.hibernate.dialect.H2Dialect
    hibernate:
      ddl-auto: create-drop
```

### Step 3: Restart Your Application

H2 will work immediately - no database installation needed!

---

## Alternative: Install PostgreSQL Locally

### Option A: Download PostgreSQL

1. Download from: https://www.postgresql.org/download/windows/
2. Install with default settings
3. Remember the password you set for `postgres` user
4. Start the service

### Option B: Use Docker (If you have Docker)

```bash
docker run --name postgres-dev -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=yourdb -p 5432:5432 -d postgres
```

Then update your `application.properties`:
```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/yourdb
spring.datasource.username=postgres
spring.datasource.password=postgres
```

### Option C: Start Existing PostgreSQL Service

If PostgreSQL is installed but not running:

**Windows:**
```powershell
# Check service name
Get-Service | Where-Object {$_.Name -like "*postgres*"}

# Start the service (replace with actual service name)
Start-Service postgresql-x64-14
# or
net start postgresql-x64-14
```

---

## Quick Test: Check if PostgreSQL is Running

```powershell
# Check if port 5432 is in use
netstat -ano | findstr ":5432"

# If nothing shows, PostgreSQL is not running
```

---

## Recommended Solution

**For development:** Use H2 (Option 1) - it's the fastest and easiest.

**For production:** Use PostgreSQL with proper setup.


