package dev.nugdev.calendarbe.domain.user.dao

enum class UserRole(
    val key: String,
    val title: String,
) {
    GUEST("guest", "Guest"),
    USER("user", "User"),
}
