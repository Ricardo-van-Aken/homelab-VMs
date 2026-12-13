variable "repositories" {
  description = "The repositories in the organisation, by name. private false: anyone who reaches the server reads it without signing in. protected false: main takes direct pushes, which the first push into an empty repository needs."
  type = map(object({
    description = optional(string, "")
    private     = optional(bool, true)
    protected   = optional(bool, true)
  }))
}
