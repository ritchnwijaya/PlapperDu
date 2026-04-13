from django.contrib import admin

def get_app_list(self, request, app_label=None):
    """
    Return a sorted list of all the installed apps that have been
    registered in this site.
    """
    # Retrieve the original list
    app_dict = self._build_app_dict(request, app_label)
    app_list = sorted(app_dict.values(), key=lambda x: x['name'].lower())

    # Define your custom order here
    # Use the 'app_label' which is usually the name of the app folder
    ordering = {
        'users': 1,
        'families': 2,
        'children': 3,
        'content': 4,
        'assessments': 5,
        'practice': 6,
        'onboarding': 7,
        'auth': 8, # Django Groups etc.
    }

    def get_order(app):
        return ordering.get(app['app_label'], 999)

    app_list.sort(key=get_order)
    return app_list


