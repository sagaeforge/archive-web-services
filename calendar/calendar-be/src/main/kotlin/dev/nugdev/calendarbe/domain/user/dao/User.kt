package dev.nugdev.calendarbe.domain.user.dao

import dev.nugdev.calendarbe.model.BaseEntity
import jakarta.persistence.Column
import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.Table

@Entity
@Table
class User(
    id: Long? = null,
    @Column
    val username: String,
    @Column
    val email: String,
    @Column
    val picture: String,
    @Enumerated(EnumType.STRING) // Enum 값 저장
    @Column
    val role: UserRole,
) : BaseEntity(id = id)
