# Sonatype IQ Component Extractor

This Python script connects to a Sonatype IQ Server, fetches a list of all applications, and extracts all the components found in a specified reporting stage (e.g., `build`, `release`). The final output is a CSV file containing detailed information about each component, sorted alphabetically by `artifactId`.

This is useful for getting a complete inventory of all components across every application in your Sonatype IQ instance for reporting or analysis.

## Prerequisites

Before running the script, you need to have Python 3 installed. You will also need the `requests` library to handle API calls.

You can install the `requests` library using pip:
```bash
pip install requests
```

## Usage

The script is run from the command line and requires three positional arguments and one optional argument.

**Command Syntax:**
```bash
python exportAllComponents.py <IQ_SERVER_URL> <USERNAME> <PASSWORD> [--stage <STAGE_NAME>]
```

### **Arguments**

1.  `IQ_SERVER_URL` (Required)
    * The full URL of your Sonatype IQ Server.
    * Example: `http://localhost:8070`

2.  `USERNAME` (Required)
    * A valid username for authenticating with the Sonatype IQ Server.

3.  `PASSWORD` (Required)
    * The password for the specified user.

4.  `--stage <STAGE_NAME>` (Optional)
    * The specific reporting stage from which to pull component data.
    * If omitted, the script defaults to the `build` stage.
    * Common stages include `build`, `stage-release`, and `release`.
    * Example: `--stage release`

### **Example Command**

```bash
python exportAllComponents.py [http://iq.mycompany.com:8070](http://iq.mycompany.com:8070) myuser mypassword --stage build
```

## Output

The script will generate a file named `sonatype_components_report.csv` in the same directory where the script is run. This file will contain the following columns:

* **artifactId**: The artifact ID of the component (e.g., `log4j-core`).
* **groupId**: The group ID of the component (e.g., `org.apache.logging.log4j`).
* **version**: The specific version of the component.
* **extension**: The file extension of the component (e.g., `jar`).
* **displayName**: The display name of the component as shown in Sonatype IQ.
* **packageUrl**: The Package URL (purl) for the component, which is a standardized way to identify it.
* **application**: The name of the application in which the component was found.
* **organisation**: The name of the organization the application belongs to.

If a component does not have a standard coordinate (like `artifactId` or `groupId`), the value will be `N/A`. The `displayName` and `packageUrl` columns can be used to provide more context in these cases.
