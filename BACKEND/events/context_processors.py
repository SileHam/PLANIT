def notifications_non_lues(request):
    if request.user.is_authenticated:
        return {
            "notifications_non_lues_count": request.user.notification_set.filter(
                est_lue=False
            ).count(),
            "notifications_navbar": request.user.notification_set.all()[:5],
        }
    return {"notifications_non_lues_count": 0, "notifications_navbar": []}
