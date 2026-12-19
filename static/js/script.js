$(function () {
    const form = $("#btnRegister").closest("form");
    if (!form.length) return;

    function feedback(message, ok) {
        $("#acknowledge").stop(true, true).text(message).css("color", ok ? "green" : "red")
            .show().delay(3000).fadeOut();
    }

    function resetForm() {
        form[0].reset();
        $("#stream_id").val("");
        $("#btnRegister").text("Add");
    }

    let saving = false;
    form.on("submit", function (event) {
        event.preventDefault();
        if (saving) return;
        saving = true;
        $("#btnRegister").prop("disabled", true);
        const id = $("#stream_id").val();
        $.ajax({
            url: id ? `/stream/edit/${encodeURIComponent(id)}/` : "/stream/add/",
            method: "POST",
            data: form.serialize()
        }).done(function (response) {
            resetForm();
            $("#streamList").html(response.streams);
            feedback(response.message, true);
        }).fail(function (error) {
            feedback(error.responseJSON?.message || "An error occurred", false);
        }).always(function () {
            saving = false;
            $("#btnRegister").prop("disabled", false);
        });
    });

    $(document).on("click", ".edit-btn", function (event) {
        event.preventDefault();
        if (saving) return;
        $("#stream_id").val($(this).attr("data-id"));
        $("#stream_name").val($(this).attr("data-name"));
        $("#stream_description").val($(this).attr("data-description"));
        $("#btnRegister").text("Update");
        $("#stream_name").trigger("focus");
    });

    $(document).on("click", ".delete-btn", function (event) {
        event.preventDefault();
        const button = $(this);
        const id = button.attr("data-id");
        if (saving || !window.confirm("Delete this stream and its associated subjects?")) return;
        saving = true;
        button.prop("disabled", true);
        $("#btnRegister").prop("disabled", true);
        $.ajax({
            url: `/stream/delete/${encodeURIComponent(id)}`,
            method: "POST",
            data: { csrfmiddlewaretoken: form.find("input[name=csrfmiddlewaretoken]").val() }
        }).done(function (response) {
            if ($("#stream_id").val() === id) resetForm();
            $("#streamList").html(response.streams);
            feedback(response.message, true);
        }).fail(function (error) {
            feedback(error.responseJSON?.message || "Failed to delete the stream", false);
        }).always(function () {
            saving = false;
            button.prop("disabled", false);
            $("#btnRegister").prop("disabled", false);
        });
    });
});
