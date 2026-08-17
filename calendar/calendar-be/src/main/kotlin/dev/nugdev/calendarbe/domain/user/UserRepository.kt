package dev.nugdev.calendarbe.domain.user

import dev.nugdev.calendarbe.domain.user.dao.User
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.data.jpa.repository.JpaRepository

interface UserRepository : JpaRepository<User, Long> {
    fun findAllByEmailIn(
        emails: List<String>,
        pageable: Pageable,
    ): Page<User>
}
