import argparse
import csv
import requests
import sys
from requests.auth import HTTPBasicAuth

def get_all_organizations(base_url, auth):
    """
    Fetches all organizations from the Sonatype IQ Server.
    """
    api_url = f"{base_url}/api/v2/organizations"
    try:
        print("Fetching organizations...")
        response = requests.get(api_url, auth=auth)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
        print("Successfully fetched organizations.")
        return response.json().get('organizations', [])
    except requests.exceptions.RequestException as e:
        print(f"Error fetching organizations: {e}", file=sys.stderr)
        sys.exit(1)

def get_all_applications(base_url, auth):
    """
    Fetches all applications from the Sonatype IQ Server.
    """
    api_url = f"{base_url}/api/v2/applications"
    try:
        print("Fetching applications...")
        response = requests.get(api_url, auth=auth)
        response.raise_for_status()
        print("Successfully fetched applications.")
        return response.json().get('applications', [])
    except requests.exceptions.RequestException as e:
        print(f"Error fetching applications: {e}", file=sys.stderr)
        sys.exit(1)

def get_application_components(base_url, auth, application, stage_id):
    """
    Fetches all components for a specific application report from the Sonatype IQ Server.
    It first finds the list of all reports for an application using the internal ID,
    then fetches the raw component data for the specified stage.
    """
    app_internal_id = application.get('id')
    app_name = application.get('name') # Used for more readable log messages

    # This endpoint requires the application's internal ID to get a list of all its reports.
    reports_list_url = f"{base_url}/api/v2/reports/applications/{app_internal_id}"
    try:
        response = requests.get(reports_list_url, auth=auth)
        response.raise_for_status()
        reports_list = response.json()

        # Find the report that matches the desired stage
        target_report_url = None
        for report in reports_list:
            if report.get('stage') == stage_id:
                # The reportDataUrl gives us the relative path to the raw data
                target_report_url = report.get('reportDataUrl')
                break

        if not target_report_url:
            print(f"Warning: No '{stage_id}' stage report found for application '{app_name}'. Skipping.", file=sys.stderr)
            return []

        # Now fetch the raw component data from the specific report URL
        component_data_url = f"{base_url}/{target_report_url.lstrip('/')}"
        component_response = requests.get(component_data_url, auth=auth)
        component_response.raise_for_status()
        report_data = component_response.json()
        return report_data.get('components', [])

    except requests.exceptions.RequestException as e:
        print(f"Error fetching report list for application '{app_name}': {e}", file=sys.stderr)
        return [] # Return empty list to continue with other applications

def main():
    """
    Main function to orchestrate fetching data from Sonatype IQ, processing it,
    and writing it to a CSV file.
    """
    parser = argparse.ArgumentParser(description="Generate a CSV report of all components from Sonatype IQ Server.")
    parser.add_argument("iq_server_url", help="URL of the Sonatype IQ Server (e.g., http://localhost:8070)")
    parser.add_argument("username", help="Your Sonatype IQ Server username")
    parser.add_argument("password", help="Your Sonatype IQ Server password")
    parser.add_argument("--stage", default="build", help="The report stage to fetch (e.g., 'build', 'release'). Defaults to 'build'.")
    args = parser.parse_args()

    # Set up authentication
    auth = HTTPBasicAuth(args.username, args.password)
    base_url = args.iq_server_url.rstrip('/')

    # Fetch organizations and create a lookup dictionary
    organizations = get_all_organizations(base_url, auth)
    org_lookup = {org['id']: org['name'] for org in organizations}

    # Fetch all applications
    applications = get_all_applications(base_url, auth)

    all_components_data = []
    app_count = len(applications)
    print(f"\nFound {app_count} applications. Fetching component reports for the '{args.stage}' stage...")

    # Iterate through each application to get its components
    for i, app in enumerate(applications):
        app_name = app.get('name', 'Unknown Application')
        org_name = org_lookup.get(app.get('organizationId'), 'Unknown Organization')
        print(f"Processing application {i+1}/{app_count}: '{app_name}' in organization '{org_name}'")

        # Pass the entire application object to the function
        components = get_application_components(base_url, auth, app, args.stage)
        if not components:
            continue

        for comp in components:
            # Extract component coordinates
            # Some components might have a null 'componentIdentifier', so we handle that by defaulting to an empty dictionary.
            identifier = comp.get('componentIdentifier') or {}
            coordinates = identifier.get('coordinates', {})

            component_details = {
                'artifactId': coordinates.get('artifactId', 'N/A'),
                'groupId': coordinates.get('groupId', 'N/A'),
                'version': coordinates.get('version', 'N/A'),
                'extension': coordinates.get('extension', 'N/A'),
                'displayName': comp.get('displayName', 'N/A'),
                'packageUrl': comp.get('packageUrl', 'N/A'),
                'application': app_name,
                'organisation': org_name,
            }
            all_components_data.append(component_details)

    if not all_components_data:
        print("\nNo components found across all application reports.")
        return

    # Sort the collected data by 'artifactId' alphabetically
    print("\nSorting all components by artifactId...")
    sorted_components = sorted(all_components_data, key=lambda x: x['artifactId'])

    # Write the data to a CSV file
    output_filename = 'sonatype_components_report.csv'
    print(f"Writing data to {output_filename}...")
    try:
        with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['artifactId', 'groupId', 'version', 'extension', 'displayName', 'packageUrl', 'application', 'organisation']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(sorted_components)
        print(f"\nSuccessfully generated {output_filename} with {len(sorted_components)} components.")
    except IOError as e:
        print(f"Error writing to CSV file: {e}", file=sys.stderr)

if __name__ == '__main__':
    main()
